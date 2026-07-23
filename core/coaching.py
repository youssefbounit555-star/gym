from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from .models import (
    AIConversation,
    AIRequestLog,
    BodyMeasurement,
    BodyScan,
    DailyReadiness,
    Exercise,
    Goal,
    MachineProgress,
    Meal,
    PersonalRecord,
    SessionExercise,
    TrainingProgram,
    WaterLog,
    WorkoutLog,
    WorkoutPlanEvent,
    WorkoutSession,
)
from .services import day_summary, health_summary, suggested_weight_for_log, update_personal_record


INTENSITY_MODIFIERS = {
    "full": Decimal("1.00"),
    "moderate": Decimal("0.85"),
    "light": Decimal("0.60"),
    "recovery": Decimal("0.00"),
}

PAIN_KEYWORDS = {
    "كتف": ("كتف", "shoulder", "chest", "صدر"),
    "shoulder": ("كتف", "shoulder", "chest", "صدر"),
    "ظهر": ("ظهر", "back", "lat"),
    "back": ("ظهر", "back", "lat"),
    "ركبة": ("فخذ", "أرجل", "quadriceps", "legs", "glutes"),
    "knee": ("فخذ", "أرجل", "quadriceps", "legs", "glutes"),
    "صدر": ("صدر", "chest"),
    "chest": ("صدر", "chest"),
    "مرفق": ("بايسبس", "ترايسبس", "biceps", "triceps"),
    "elbow": ("بايسبس", "ترايسبس", "biceps", "triceps"),
}


def latest_readiness(user, date=None):
    date = date or timezone.localdate()
    return DailyReadiness.objects.filter(user=user, date=date).first()


def _blocked_by_pain(exercise, pain_text):
    if not pain_text:
        return False
    pain_text = pain_text.lower()
    muscle_text = " ".join(
        [exercise.target_muscles, exercise.target_muscles_en, exercise.secondary_muscles]
    ).lower()
    for pain_word, muscle_words in PAIN_KEYWORDS.items():
        if pain_word in pain_text and any(word in muscle_text for word in muscle_words):
            return True
    return False


def _home_alternative(exercise):
    target = exercise.target_muscles_en or exercise.target_muscles
    return (
        Exercise.objects.filter(status="published", equipment="Bodyweight")
        .filter(target_muscles_en__icontains=target.split(",")[0].strip())
        .exclude(pk=exercise.pk)
        .first()
    )


def adaptive_program_day(user, date=None, requested_day=None):
    date = date or timezone.localdate()
    profile = user.profile
    program = profile.active_program or TrainingProgram.objects.filter(
        is_template=True,
        level=profile.experience_level,
        location="home" if profile.equipment_available == "home" else "gym",
    ).first() or TrainingProgram.objects.filter(is_template=True).first()

    readiness = latest_readiness(user, date)
    intensity = readiness.intensity if readiness else "moderate"
    modifier = INTENSITY_MODIFIERS[intensity]
    schedule = program.weekly_schedule if program else []
    day_number = int(requested_day or (date.weekday() + 1))
    day = None
    if program and not program.is_template and not requested_day:
        moved_here = WorkoutPlanEvent.objects.filter(
            user=user,
            program=program,
            scheduled_date=date,
            status="postponed",
        ).first()
        changed_today = WorkoutPlanEvent.objects.filter(
            user=user,
            program=program,
            original_date=date,
        ).first()
        if moved_here:
            day_number = moved_here.original_date.weekday() + 1
            day = next((item for item in schedule if int(item.get("day", 0)) == day_number), None)
        elif changed_today:
            day = None
        else:
            day = next(
                (item for item in schedule if int(item.get("weekday", -1)) == date.weekday()),
                None,
            )
    else:
        day = next((item for item in schedule if int(item.get("day", 0)) == day_number), None)
    if day is None and schedule and (not program or program.is_template):
        day = schedule[(day_number - 1) % len(schedule)]
    if day is None and program and not program.is_template:
        day = {
            "day": day_number,
            "title_ar": "يوم راحة",
            "title_en": "Rest day",
            "title_fr": "Jour de repos",
            "focus_ar": "تعافٍ وحركة خفيفة",
            "focus_en": "Recovery and light movement",
            "focus_fr": "Recuperation et mouvement leger",
            "exercises": [],
        }
    day = day or {
        "day": day_number,
        "title_ar": "حصة جسم كامل",
        "title_en": "Full body session",
        "title_fr": "Seance corps entier",
        "focus_ar": "حركة متوازنة",
        "focus_en": "Balanced movement",
        "focus_fr": "Mouvement equilibre",
        "exercises": [],
    }

    pain_text = " ".join(filter(None, [profile.injuries, readiness.pain_areas if readiness else ""]))
    exercise_lookup = {exercise.name: exercise for exercise in Exercise.objects.filter(status="published")}
    resolved = []
    warnings = []
    for row in day.get("exercises", []):
        if isinstance(row, dict):
            exercise = Exercise.objects.filter(
                pk=row.get("exercise_id"), status="published"
            ).first()
            name = exercise.name if exercise else ""
            sets = row.get("sets", 3)
            reps = row.get("reps", "8-12")
            rest_seconds = row.get("rest_seconds", 90)
        else:
            name, sets, reps, rest_seconds = row
            exercise = exercise_lookup.get(name)
        if not exercise:
            continue
        if _blocked_by_pain(exercise, pain_text):
            warnings.append(f"تم استبعاد {exercise.name_ar or exercise.name} بسبب منطقة الألم المسجلة.")
            continue

        alternative = None
        if profile.equipment_available == "home" and exercise.equipment not in {"Bodyweight", "Dumbbells", "Dumbbell"}:
            alternative = _home_alternative(exercise)
            if alternative:
                exercise = alternative
                warnings.append(f"استُبدل {name} بتمرين منزلي متاح.")

        adjusted_sets = max(1, round(int(sets) * float(modifier))) if modifier else 0
        progress = MachineProgress.objects.filter(user=user, exercise=exercise).first()
        previous = WorkoutLog.objects.filter(user=user, exercise=exercise).first()
        suggested = progress.suggested_next_weight if progress else (previous.weight_kg if previous else Decimal("0"))
        resolved.append(
            {
                "exercise": exercise,
                "sets": adjusted_sets,
                "original_sets": sets,
                "reps": reps,
                "rest_seconds": rest_seconds,
                "suggested_weight": suggested,
                "previous": previous,
                "alternative": alternative,
            }
        )

    recent_sessions = list(
        WorkoutSession.objects.filter(user=user, status="completed").order_by("-completed_at")[:3]
    )
    deload = False
    if len(recent_sessions) == 3:
        volumes = [float(item.total_volume) for item in recent_sessions]
        deload = volumes[0] < volumes[1] * 0.9 and volumes[1] < volumes[2] * 0.9
        if deload:
            modifier = min(modifier, Decimal("0.60"))
            warnings.append("انخفض حجم آخر ثلاث حصص؛ هذا الأسبوع مناسب لتخفيف الحمل.")
            for item in resolved:
                item["sets"] = max(1, round(item["original_sets"] * 0.6))

    if intensity == "recovery":
        resolved = []
        warnings.append("درجة الجاهزية منخفضة؛ الخطة اليوم تعافٍ وحركة خفيفة فقط.")

    return {
        "program": program,
        "day": day,
        "day_number": int(day.get("day", day_number)),
        "exercises": resolved,
        "readiness": readiness,
        "intensity": intensity,
        "modifier": modifier,
        "warnings": warnings,
        "deload": deload,
        "is_rest": not resolved,
    }


def next_meal_recommendation(user, health, summary):
    profile = user.profile
    program = profile.active_program
    meal_plan = program.meal_plan if program else []
    meal_index = min(len(summary["meals"]), max(len(meal_plan) - 1, 0))
    remaining_protein = max(health["macros"]["protein"] - float(summary["protein"]), 0)
    remaining_calories = max(health["macros"]["calories"] - summary["calories"], 0)
    if meal_plan:
        item = meal_plan[meal_index]
        return {
            **item,
            "remaining_protein": round(remaining_protein),
            "remaining_calories": round(remaining_calories),
        }
    return {
        "name_ar": "وجبة غنية بالبروتين",
        "name_en": "High-protein meal",
        "name_fr": "Repas riche en proteines",
        "portion": "30-40 g protein",
        "remaining_protein": round(remaining_protein),
        "remaining_calories": round(remaining_calories),
    }


def coach_snapshot(user):
    today = timezone.localdate()
    health = health_summary(user.profile)
    summary = day_summary(user, today)
    recent_start = today - timedelta(days=29)
    previous_start = recent_start - timedelta(days=30)
    recent_logs = WorkoutLog.objects.filter(user=user, date__gte=recent_start)
    previous_logs = WorkoutLog.objects.filter(user=user, date__gte=previous_start, date__lt=recent_start)
    recent_volume = sum(log.volume for log in recent_logs)
    previous_volume = sum(log.volume for log in previous_logs)
    volume_delta = round(((recent_volume - previous_volume) / previous_volume) * 100) if previous_volume else None
    readiness = latest_readiness(user, today)
    return {
        "date": str(today),
        "goal": user.profile.goal,
        "weight_kg": float(user.profile.weight_kg),
        "calories_today": summary["calories"],
        "calorie_target": health["macros"]["calories"],
        "protein_today": float(summary["protein"]),
        "protein_target": health["macros"]["protein"],
        "water_ml": summary["water_ml"],
        "water_target_ml": health["water_target_ml"],
        "workouts_30d": recent_logs.count(),
        "volume_30d": round(recent_volume),
        "volume_delta_pct": volume_delta,
        "readiness": readiness.score if readiness else None,
    }


def _chart_points(items, value_key, width=640, height=180):
    values = [float(item[value_key]) for item in items if item.get(value_key) is not None]
    if not values:
        return ""
    minimum = min(values)
    maximum = max(values)
    spread = max(maximum - minimum, 1)
    denominator = max(len(values) - 1, 1)
    points = []
    for index, value in enumerate(values):
        x = round((index / denominator) * width, 1)
        y = round(height - (((value - minimum) / spread) * (height - 20)) - 10, 1)
        points.append(f"{x},{y}")
    return " ".join(points)


def progress_story(user, days=90):
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)
    measurements = list(
        BodyMeasurement.objects.filter(user=user, date__gte=start).order_by("date", "id").values(
            "date", "weight_kg", "body_fat", "waist_cm"
        )
    )
    logs = list(WorkoutLog.objects.filter(user=user, date__gte=start).order_by("date", "id"))
    volume_by_date = {}
    for log in logs:
        volume_by_date[log.date] = volume_by_date.get(log.date, 0) + log.volume
    volume_points = [{"date": date, "volume": round(volume)} for date, volume in sorted(volume_by_date.items())]

    current_start = today - timedelta(days=29)
    previous_start = today - timedelta(days=59)
    current_logs = [log for log in logs if log.date >= current_start]
    previous_logs = [log for log in logs if previous_start <= log.date < current_start]
    current_volume = sum(log.volume for log in current_logs)
    previous_volume = sum(log.volume for log in previous_logs)

    def delta(current, previous):
        return round(((current - previous) / previous) * 100) if previous else None

    weight_change = None
    if len(measurements) >= 2:
        weight_change = round(float(measurements[-1]["weight_kg"] - measurements[0]["weight_kg"]), 1)

    forecast = None
    weight_goal = Goal.objects.filter(user=user, goal_type="weight").first()
    if weight_goal and len(measurements) >= 2:
        first = measurements[0]
        last = measurements[-1]
        elapsed_weeks = max((last["date"] - first["date"]).days / 7, 1 / 7)
        weekly_rate = (float(last["weight_kg"]) - float(first["weight_kg"])) / elapsed_weeks
        remaining = float(weight_goal.target_value) - float(last["weight_kg"])
        if weekly_rate and remaining / weekly_rate > 0:
            weeks = round(abs(remaining / weekly_rate))
            forecast = {
                "weeks": weeks,
                "date": today + timedelta(weeks=weeks),
                "weekly_rate": round(weekly_rate, 2),
                "target": weight_goal.target_value,
            }

    timeline = []
    for item in BodyMeasurement.objects.filter(user=user).order_by("-date", "-id")[:5]:
        timeline.append({"date": item.date, "type": "measurement", "title": "قياس جسم", "title_en": "Body measurement", "title_fr": "Mesure corporelle", "detail": f"{item.weight_kg} kg · دهون {item.body_fat or '--'}%", "detail_en": f"{item.weight_kg} kg · body fat {item.body_fat or '--'}%", "detail_fr": f"{item.weight_kg} kg · masse grasse {item.body_fat or '--'}%"})
    for item in WorkoutSession.objects.filter(user=user, status="completed").order_by("-completed_at")[:5]:
        timeline.append({
            "date": item.completed_at.date(),
            "type": "workout",
            "title": item.title,
            "title_en": item.title,
            "title_fr": item.title,
            "detail": f"حجم {item.total_volume} kg",
            "detail_en": f"Volume {item.total_volume} kg",
            "detail_fr": f"Volume {item.total_volume} kg",
        })
    for item in PersonalRecord.objects.filter(user=user).order_by("-achieved_at")[:5]:
        timeline.append({"date": item.achieved_at, "type": "record", "title": "رقم شخصي", "title_en": "Personal record", "title_fr": "Record personnel", "detail": f"{item.title} · {item.value}", "detail_en": f"{item.title} · {item.value}", "detail_fr": f"{item.title} · {item.value}"})
    for item in BodyScan.objects.filter(user=user).order_by("-created_at")[:3]:
        timeline.append({"date": item.created_at.date(), "type": "scan", "title": "Body Scan", "title_en": "Body scan", "title_fr": "Scan corporel", "detail": f"توازن {item.symmetry_score}/100", "detail_en": f"Symmetry {item.symmetry_score}/100", "detail_fr": f"Symetrie {item.symmetry_score}/100"})
    timeline.sort(key=lambda item: item["date"], reverse=True)

    return {
        "measurements": measurements,
        "volume_points": volume_points,
        "weight_polyline": _chart_points(measurements, "weight_kg"),
        "fat_polyline": _chart_points(measurements, "body_fat"),
        "volume_polyline": _chart_points(volume_points, "volume"),
        "weight_min": min((item["weight_kg"] for item in measurements), default=None),
        "weight_max": max((item["weight_kg"] for item in measurements), default=None),
        "current_workouts": len(current_logs),
        "previous_workouts": len(previous_logs),
        "workout_delta": delta(len(current_logs), len(previous_logs)),
        "current_volume": round(current_volume),
        "previous_volume": round(previous_volume),
        "volume_delta": delta(current_volume, previous_volume),
        "weight_change": weight_change,
        "forecast": forecast,
        "timeline": timeline[:15],
        "report_summary": (
            f"خلال آخر 30 يومًا سجلت {len(current_logs)} تمرينًا بحجم إجمالي {round(current_volume)} كغ. "
            + (f"تغيّر الحجم {delta(current_volume, previous_volume):+d}% مقارنة بالشهر السابق. " if delta(current_volume, previous_volume) is not None else "لا توجد فترة سابقة كافية للمقارنة. ")
            + (f"تغيّر الوزن {weight_change:+.1f} كغ خلال فترة الرسم." if weight_change is not None else "أضف قياسين على الأقل لتحليل اتجاه الوزن.")
        ),
        "report_summary_en": (
            f"In the last 30 days, you logged {len(current_logs)} workouts with {round(current_volume)} kg of total volume. "
            + (f"Volume changed by {delta(current_volume, previous_volume):+d}% compared with the previous month. " if delta(current_volume, previous_volume) is not None else "There is not enough earlier data for a comparison. ")
            + (f"Weight changed by {weight_change:+.1f} kg over the chart period." if weight_change is not None else "Add at least two measurements to analyze your weight trend.")
        ),
        "report_summary_fr": (
            f"Au cours des 30 derniers jours, vous avez enregistre {len(current_logs)} seances pour un volume total de {round(current_volume)} kg. "
            + (f"Le volume a varie de {delta(current_volume, previous_volume):+d}% par rapport au mois precedent. " if delta(current_volume, previous_volume) is not None else "Les donnees anterieures sont insuffisantes pour une comparaison. ")
            + (f"Le poids a varie de {weight_change:+.1f} kg sur la periode du graphique." if weight_change is not None else "Ajoutez au moins deux mesures pour analyser la tendance du poids.")
        ),
    }


def coach_response_variants(user, prompt, snapshot=None):
    """Build every UI language from the same snapshot, including old conversations."""
    snapshot = snapshot or coach_snapshot(user)
    text = prompt.lower()
    if any(word in text for word in ("صدر", "chest", "bench")):
        chest_logs = WorkoutLog.objects.filter(user=user, exercise__target_muscles__icontains="الصدر")[:20]
        best = max((float(log.weight_kg) for log in chest_logs), default=0)
        count = len(chest_logs)
        return {
            "ar": f"راجعت سجل الصدر لديك: {count} تسجيلًا حديثًا وأفضل وزن {best:g} كغ. إذا توقف التقدم، حافظ على تمرين ضغط أساسي مرتين أسبوعيًا، واجعل الزيادة فقط بعد إكمال الحد الأعلى من التكرارات في حصتين متتاليتين. راقب أيضًا النوم والبروتين لأنهما يؤثران مباشرة في الأداء.",
            "en": f"I reviewed your chest log: {count} recent entries and a best load of {best:g} kg. If progress has stalled, keep one main press twice a week and increase the load only after reaching the top of the rep range in two consecutive sessions. Also monitor sleep and protein because both directly affect performance.",
            "fr": f"J'ai analyse votre suivi des pectoraux : {count} entrees recentes et une meilleure charge de {best:g} kg. Si la progression stagne, gardez un mouvement de pousse principal deux fois par semaine et n'augmentez la charge qu'apres avoir atteint le haut de la plage de repetitions pendant deux seances consecutives. Surveillez aussi le sommeil et les proteines.",
        }
    if any(word in text for word in ("أكل", "غذ", "protein", "بروتين", "سعر", "eat", "food", "nutrition", "meal", "manger", "repas")):
        remaining_protein = max(snapshot["protein_target"] - snapshot["protein_today"], 0)
        remaining_calories = max(snapshot["calorie_target"] - snapshot["calories_today"], 0)
        return {
            "ar": f"تبقّى لك اليوم نحو {remaining_protein:.0f}غ بروتين و{remaining_calories:.0f} سعرة. اختر وجبة يسهل قياسها: مصدر بروتين واضح، خضار، وكمية كارب تناسب السعرات المتبقية.",
            "en": f"You have about {remaining_protein:.0f} g of protein and {remaining_calories:.0f} calories remaining today. Choose an easy-to-measure meal with a clear protein source, vegetables and enough carbohydrates to fit your remaining calories.",
            "fr": f"Il vous reste environ {remaining_protein:.0f} g de proteines et {remaining_calories:.0f} calories aujourd'hui. Choisissez un repas facile a mesurer avec une source claire de proteines, des legumes et une quantite de glucides adaptee aux calories restantes.",
        }
    if any(word in text for word in ("تعب", "نوم", "recovery", "استشف", "deload", "sleep", "fatigue", "recuper")):
        readiness = snapshot["readiness"]
        readiness_ar = readiness if readiness is not None else "غير مسجلة"
        readiness_en = readiness if readiness is not None else "not logged"
        readiness_fr = readiness if readiness is not None else "non renseignee"
        return {
            "ar": f"درجة جاهزيتك اليوم {readiness_ar}. سجّل النوم والتعب والألم أولًا؛ عند درجة أقل من 60 سأخفض حجم الحصة، وعند وجود ألم سأستبعد العضلات المتأثرة من خطة اليوم.",
            "en": f"Your readiness score today is {readiness_en}. Log sleep, fatigue and pain first. Below 60, I will reduce workout volume; when pain is present, I will exclude affected muscles from today's plan.",
            "fr": f"Votre score de preparation aujourd'hui est {readiness_fr}. Notez d'abord le sommeil, la fatigue et la douleur. En dessous de 60, je reduirai le volume de la seance ; en cas de douleur, j'exclurai les muscles concernes du programme du jour.",
        }
    if any(word in text for word in ("تقدم", "قوة", "وزن", "progress", "strength", "weight", "stagn")):
        delta = snapshot["volume_delta_pct"]
        delta_ar = f"تغيّر حجم التدريب {delta:+d}% عن الشهر السابق" if delta is not None else "لا توجد فترة سابقة كافية للمقارنة"
        delta_en = f"training volume changed by {delta:+d}% from the previous month" if delta is not None else "there is not enough earlier data for comparison"
        delta_fr = f"le volume d'entrainement a varie de {delta:+d}% par rapport au mois precedent" if delta is not None else "les donnees anterieures sont insuffisantes pour une comparaison"
        return {
            "ar": f"خلال 30 يومًا سجّلت {snapshot['workouts_30d']} تمارين بحجم {snapshot['volume_30d']} كغ؛ {delta_ar}. أفضل قرار الآن هو تثبيت عدد الحصص أسبوعين ومراقبة أفضل وزن وجودة التكرارات بدل تغيير البرنامج بسرعة.",
            "en": f"Over the last 30 days, you logged {snapshot['workouts_30d']} workouts with {snapshot['volume_30d']} kg of volume; {delta_en}. The best next step is to keep the same weekly frequency for two weeks and monitor your best load and rep quality instead of changing the plan too quickly.",
            "fr": f"Au cours des 30 derniers jours, vous avez enregistre {snapshot['workouts_30d']} seances pour un volume de {snapshot['volume_30d']} kg ; {delta_fr}. La meilleure decision est de garder la meme frequence pendant deux semaines et de suivre la meilleure charge ainsi que la qualite des repetitions avant de changer le programme.",
        }

    goal_variants = {
        "خسارة الدهون وبناء العضلات": ("Fat loss and muscle gain", "Perte de graisse et prise de muscle"),
        "زيادة الكتلة العضلية": ("Muscle gain", "Prise de masse musculaire"),
        "لياقة عامة": ("General fitness", "Condition physique generale"),
    }
    goal_en, goal_fr = goal_variants.get(snapshot["goal"], (snapshot["goal"], snapshot["goal"]))
    return {
        "ar": f"هدفك الحالي هو: {snapshot['goal']}. اليوم سجّلت {snapshot['calories_today']} من {snapshot['calorie_target']} سعرة و{snapshot['water_ml']} من {snapshot['water_target_ml']} مل ماء. اسألني عن تمرين محدد، التغذية، الاستشفاء أو سبب توقف التقدم لأحلل الجزء المناسب من سجلك.",
        "en": f"Your current goal is {goal_en}. Today you logged {snapshot['calories_today']} of {snapshot['calorie_target']} calories and {snapshot['water_ml']} of {snapshot['water_target_ml']} ml of water. Ask me about a specific exercise, nutrition, recovery or stalled progress and I will analyze the relevant part of your history.",
        "fr": f"Votre objectif actuel est : {goal_fr}. Aujourd'hui, vous avez enregistre {snapshot['calories_today']} calories sur {snapshot['calorie_target']} et {snapshot['water_ml']} ml d'eau sur {snapshot['water_target_ml']} ml. Interrogez-moi sur un exercice, la nutrition, la recuperation ou une progression bloquee pour que j'analyse la partie pertinente de votre historique.",
    }


def data_coach_response(user, prompt):
    snapshot = coach_snapshot(user)
    responses = coach_response_variants(user, prompt, snapshot)

    conversation = AIConversation.objects.create(
        user=user,
        prompt=prompt,
        response=responses["ar"],
        context_snapshot=snapshot,
    )
    AIRequestLog.objects.create(
        user=user,
        request_type="coach",
        provider="fitforge-data-coach",
        model_name="rules-v1",
        status="success",
    )
    return conversation


@transaction.atomic
def create_live_session(user, requested_day=None):
    active = WorkoutSession.objects.filter(user=user, status="active").first()
    if active:
        return active
    plan = adaptive_program_day(user, requested_day=requested_day)
    day = plan["day"]
    session = WorkoutSession.objects.create(
        user=user,
        program=plan["program"],
        readiness=plan["readiness"],
        day_number=plan["day_number"],
        title=day.get("title_ar") or day.get("title_en") or "تمرين اليوم",
        intensity_modifier=plan["modifier"],
    )
    for index, item in enumerate(plan["exercises"], start=1):
        SessionExercise.objects.create(
            session=session,
            exercise=item["exercise"],
            alternative_exercise=item["alternative"],
            order=index,
            target_sets=item["sets"],
            target_reps=str(item["reps"]),
            rest_seconds=item["rest_seconds"],
            suggested_weight=item["suggested_weight"],
        )
    return session


@transaction.atomic
def finish_live_session(session):
    if session.status == "completed":
        return []
    new_records = []
    total_volume = Decimal("0")
    for session_exercise in session.session_exercises.select_related("exercise"):
        sets = list(session_exercise.sets.all())
        if not sets:
            continue
        total_volume += sum((item.volume for item in sets), Decimal("0"))
        best_set = max(sets, key=lambda item: (item.weight_kg, item.reps))
        log = WorkoutLog.objects.create(
            user=session.user,
            exercise=session_exercise.exercise,
            exercise_name=session_exercise.exercise.name,
            date=timezone.localdate(),
            sets=len(sets),
            reps=best_set.reps,
            weight_kg=best_set.weight_kg,
            notes=f"Live workout session #{session.pk}",
        )
        progress = MachineProgress.objects.filter(user=session.user, exercise=session_exercise.exercise).first()
        if progress is None:
            progress = MachineProgress.objects.filter(
                user=session.user, machine_name=session_exercise.exercise.name
            ).first() or MachineProgress(user=session.user, exercise=session_exercise.exercise)
        progress.exercise = session_exercise.exercise
        progress.machine_name = session_exercise.exercise.name
        progress.last_weight = best_set.weight_kg
        progress.best_weight = max(progress.best_weight or 0, best_set.weight_kg)
        progress.suggested_next_weight = suggested_weight_for_log(log)
        progress.last_used_at = log.date
        progress.save()
        if update_personal_record(log):
            new_records.append(session_exercise.exercise.name)
        session_exercise.completed = True
        session_exercise.save(update_fields=["completed"])

    session.total_volume = total_volume
    session.status = "completed"
    session.completed_at = timezone.now()
    session.save(update_fields=["total_volume", "status", "completed_at"])
    return new_records
