import json
from datetime import datetime, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.http import HttpResponseNotAllowed, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    BodyScanForm,
    BodyMeasurementForm,
    CommentForm,
    CoachMessageForm,
    CommunityPostForm,
    DailyReadinessForm,
    FoodScanImageForm,
    FoodScanResultForm,
    GoalForm,
    MealForm,
    MealItemFormSet,
    PersonalRecordForm,
    ProfileForm,
    SignUpForm,
    SleepLogForm,
    WaterLogForm,
    WorkoutLogForm,
)
from .models import (
    Achievement,
    AIConversation,
    BodyMeasurement,
    BodyScan,
    Comment,
    CommunityPost,
    DailyReadiness,
    Exercise,
    Food,
    FoodScan,
    Goal,
    Like,
    MachineProgress,
    Meal,
    MealItem,
    PersonalRecord,
    Profile,
    SleepLog,
    TrainingProgram,
    UserAchievement,
    WaterLog,
    WorkoutLog,
    WorkoutPlanEvent,
    WorkoutSession,
)
from .coaching import (
    adaptive_program_day,
    coach_response_variants,
    data_coach_response,
    latest_readiness,
    next_meal_recommendation,
    progress_story,
)
from .services import (
    analyze_body_profile,
    analyze_food_image,
    check_achievements,
    day_summary,
    health_summary,
    nvidia_api_key_configured,
    save_local_env_value,
    update_streak,
    update_personal_record,
    suggested_weight_for_log,
)
from .seed_data import EXERCISES, seed_fitness_content


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "core/home.html")


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Profile يُنشأ تلقائياً عبر signal، نحدّث الاسم فقط هنا
            profile = getattr(user, "profile", None)
            if profile and form.cleaned_data.get("first_name"):
                profile.full_name = form.cleaned_data["first_name"]
                profile.save(update_fields=["full_name"])
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, "تم إنشاء الحساب بنجاح.")
            return redirect("dashboard")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


def ensure_profile(user):
    """Fallback آمن في حال لم يُنشّط signal (مثلاً مستخدمون قدامى)."""
    profile, _ = Profile.objects.get_or_create(user=user)
    return profile


def ensure_seed_data():
    if Exercise.objects.count() < len(EXERCISES) or not Exercise.objects.filter(name="Burpee").exists():
        seed_fitness_content()
    if not Food.objects.exists():
        Food.objects.bulk_create(
            [
                Food(name="صدر دجاج", name_en="Chicken breast", name_fr="Blanc de poulet", calories=165, protein=31, carbs=0, fat=3.6),
                Food(name="أرز أبيض", name_en="White rice", name_fr="Riz blanc", calories=130, protein=2.7, carbs=28, fat=0.3),
                Food(name="شوفان", name_en="Oats", name_fr="Avoine", calories=389, protein=16.9, carbs=66, fat=6.9, fiber=10.6),
                Food(name="Greek Yogurt", name_en="Greek yogurt", name_fr="Yaourt grec", calories=97, protein=10, carbs=3.6, fat=5),
                Food(name="بيض كامل", name_en="Whole eggs", name_fr="Oeufs entiers", calories=155, protein=13, carbs=1.1, fat=11, sugar=1.1),
                Food(name="تونة معلبة", name_en="Canned tuna", name_fr="Thon en conserve", calories=116, protein=26, carbs=0, fat=1),
                Food(name="لحم بقري", name_en="Beef", name_fr="Boeuf", calories=250, protein=26, carbs=0, fat=15),
                Food(name="بطاطا حلوة", name_en="Sweet potato", name_fr="Patate douce", calories=86, protein=1.6, carbs=20, fat=0.1, fiber=3),
                Food(name="موز", name_en="Banana", name_fr="Banane", calories=89, protein=1.1, carbs=23, fat=0.3, sugar=12),
                Food(name="لوز", name_en="Almonds", name_fr="Amandes", calories=579, protein=21, carbs=22, fat=50, fiber=12),
            ]
        )
    if not Exercise.objects.exists():
        Exercise.objects.bulk_create(
            [
                Exercise(
                    name="Bench Press",
                    target_muscles="الصدر",
                    secondary_muscles="الكتف الأمامي، الترايسبس",
                    equipment="Barbell",
                    difficulty="متوسط",
                    instructions="ثبت القدمين، اسحب لوحي الكتف، وانزل بالبار بتحكم.",
                    common_mistakes="رفع الحوض، فتح المرفقين بزاوية كبيرة، لمس البار بعنف.",
                    image_url="https://images.unsplash.com/photo-1581009137042-c552e485697a?auto=format&fit=crop&w=700&q=80",
                ),
                Exercise(
                    name="Squat",
                    target_muscles="الأرجل",
                    secondary_muscles="Glutes، Core",
                    equipment="Barbell",
                    difficulty="متوسط",
                    instructions="حافظ على الظهر ثابتًا، وانزل حتى يصبح الفخذ قريبًا من التوازي.",
                    common_mistakes="انهيار الركبتين للداخل أو فقدان توازن القدم.",
                    image_url="https://images.unsplash.com/photo-1434682881908-b43d0467b798?auto=format&fit=crop&w=700&q=80",
                ),
                Exercise(
                    name="Lat Pulldown",
                    target_muscles="الظهر",
                    secondary_muscles="البايسبس",
                    equipment="Cable",
                    difficulty="مبتدئ",
                    instructions="اسحب بالمرفقين نحو الأسفل وحافظ على الصدر مرفوعًا.",
                    common_mistakes="الرجوع للخلف كثيرًا أو السحب باليدين فقط.",
                    image_url="https://images.unsplash.com/photo-1599058917765-a780eda07a3e?auto=format&fit=crop&w=700&q=80",
                ),
                Exercise(
                    name="Shoulder Press",
                    target_muscles="الأكتاف",
                    secondary_muscles="الترايسبس",
                    equipment="Dumbbells",
                    difficulty="متوسط",
                    instructions="ادفع الوزن للأعلى بدون تقويس زائد في الظهر.",
                    common_mistakes="رفع وزن أكبر من السيطرة أو غلق المرفقين بقوة.",
                    image_url="https://images.unsplash.com/photo-1532029837206-abbe2b7620e3?auto=format&fit=crop&w=700&q=80",
                ),
                Exercise(
                    name="Deadlift",
                    target_muscles="الظهر، الأرجل",
                    secondary_muscles="Core، Trapezius",
                    equipment="Barbell",
                    difficulty="محترف",
                    instructions="حافظ على الظهر مستقيماً وادفع بالأرض بعيداً عند الرفع.",
                    common_mistakes="تقويس الظهر، البدء بورك مرتفع جداً.",
                    image_url="https://images.unsplash.com/photo-1517963879433-6ad2b056d712?auto=format&fit=crop&w=700&q=80",
                ),
                Exercise(
                    name="Dumbbell Curl",
                    target_muscles="البايسبس",
                    secondary_muscles="الساعد",
                    equipment="Dumbbells",
                    difficulty="مبتدئ",
                    instructions="ثبّت المرفق وارفع الدمبل بتحكم دون تمايل.",
                    common_mistakes="استخدام الجسم للرفع أو تحريك المرفق.",
                    image_url="https://images.unsplash.com/photo-1532029837206-abbe2b7620c3?auto=format&fit=crop&w=700&q=80",
                ),
            ]
        )
    if not TrainingProgram.objects.exists():
        TrainingProgram.objects.bulk_create(
            [
                TrainingProgram(
                    name="برنامج مبتدئ 4 أيام",
                    goal="بناء عضلات وخسارة دهون",
                    level="beginner",
                    location="gym",
                    days_per_week=4,
                    description="Upper/Lower split مناسب للبداية مع تقدم تدريجي في الأوزان.",
                ),
                TrainingProgram(
                    name="برنامج تضخيم 5 أيام",
                    goal="زيادة الكتلة العضلية",
                    level="advanced",
                    location="gym",
                    days_per_week=5,
                    description="تقسيم Body-part split يركّز على مجموعة عضلية في اليوم.",
                ),
                TrainingProgram(
                    name="برنامج المنزل 3 أيام",
                    goal="لياقة عامة",
                    level="beginner",
                    location="home",
                    days_per_week=3,
                    description="Full body بدون معدات أو بمعدات بسيطة.",
                ),
            ]
        )
    if not Achievement.objects.exists():
        Achievement.objects.bulk_create(
            [
                Achievement(name="أول تمرين", description="أكملت أول حصة تدريب.", xp=100, badge="Starter"),
                Achievement(name="أول 100 كغ", description="وصلت إلى 100 كغ في تمرين أساسي.", xp=250, badge="Strong"),
                Achievement(name="أول شهر متواصل", description="حافظت على الالتزام لمدة شهر.", xp=500, badge="Streak"),
                Achievement(name="أول 100 وجبة", description="سجلت 100 وجبة.", xp=350, badge="Nutrition"),
            ]
        )


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    ensure_seed_data()
    profile = ensure_profile(request.user)
    update_streak(profile)
    today = timezone.localdate()
    summary = day_summary(request.user, today)
    health = health_summary(profile)
    readiness = latest_readiness(request.user, today)
    readiness_form = DailyReadinessForm(instance=readiness)
    today_plan = adaptive_program_day(request.user, today)
    next_meal = next_meal_recommendation(request.user, health, summary)
    water_remaining = max(health["water_target_ml"] - summary["water_ml"], 0)
    sleep = SleepLog.objects.filter(user=request.user).first()
    main_goal = Goal.objects.filter(user=request.user).order_by("deadline", "id").first()
    active_session = WorkoutSession.objects.filter(user=request.user, status="active").first()
    latest_conversation = AIConversation.objects.filter(user=request.user).order_by("-created_at").first()
    context = {
        "profile": profile,
        "summary": summary,
        "health": health,
        "readiness": readiness,
        "readiness_form": readiness_form,
        "today_plan": today_plan,
        "next_meal": next_meal,
        "water_remaining": water_remaining,
        "sleep": sleep,
        "main_goal": main_goal,
        "active_session": active_session,
        "latest_conversation": latest_conversation,
        "section": "dashboard",
    }
    return render(request, "core/dashboard.html", context)


@login_required
@require_POST
def readiness_check(request):
    today = timezone.localdate()
    existing = DailyReadiness.objects.filter(user=request.user, date=today).first()
    form = DailyReadinessForm(request.POST, instance=existing)
    if form.is_valid():
        readiness = form.save(commit=False)
        readiness.user = request.user
        readiness.date = today
        readiness.save()
        messages.success(request, f"درجة جاهزيتك اليوم {readiness.score}/100. تم تعديل الخطة وفقًا لها.")
    else:
        messages.error(request, "راجع قيم فحص الجاهزية.")
    return redirect("dashboard")


@login_required
def coach(request):
    if request.method == "POST":
        form = CoachMessageForm(request.POST)
        if form.is_valid():
            data_coach_response(request.user, form.cleaned_data["prompt"])
            return redirect("coach")
    else:
        form = CoachMessageForm()
    conversations = list(AIConversation.objects.filter(user=request.user).order_by("-created_at")[:20])
    for conversation in conversations:
        responses = coach_response_variants(
            request.user,
            conversation.prompt,
            conversation.context_snapshot or None,
        )
        conversation.response_ar = responses["ar"]
        conversation.response_en = responses["en"]
        conversation.response_fr = responses["fr"]
    return render(
        request,
        "core/coach.html",
        {"form": form, "conversations": reversed(conversations), "section": "coach"},
    )


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------

@login_required
def profile(request):
    profile_obj = ensure_profile(request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "تم تحديث الملف الشخصي.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile_obj)
    return render(request, "core/profile.html", {"form": form, "profile": profile_obj, "section": "profile"})


# ---------------------------------------------------------------------------
# Nutrition
# ---------------------------------------------------------------------------

@login_required
def nutrition(request):
    ensure_seed_data()
    meal_instance = Meal(user=request.user)
    if request.method == "POST":
        form = MealForm(request.POST, instance=meal_instance)
        item_formset = MealItemFormSet(request.POST, instance=meal_instance, prefix="items")
        if form.is_valid() and item_formset.is_valid():
            meal = form.save(commit=False)
            meal.user = request.user
            meal.save()
            item_formset.instance = meal
            item_formset.save()
            meal.recalculate_totals()
            update_streak(ensure_profile(request.user))
            unlocked = check_achievements(request.user)
            if unlocked:
                messages.success(request, "🎉 فتحت إنجازاً جديداً: " + "، ".join(unlocked))
            messages.success(request, "تمت إضافة الوجبة.")
            return redirect("nutrition")
    else:
        form = MealForm(instance=meal_instance)
        item_formset = MealItemFormSet(instance=meal_instance, prefix="items")
    meals = Meal.objects.filter(user=request.user).prefetch_related("items")
    foods = Food.objects.all()
    foods_paginator = Paginator(foods, 8)
    foods_page = foods_paginator.get_page(request.GET.get("foods_page"))
    return render(
        request,
        "core/nutrition.html",
        {
            "form": form,
            "item_formset": item_formset,
            "meals": meals,
            "foods_page": foods_page,
            "food_catalog": list(foods.values("id", "name", "name_en", "name_fr")),
            "section": "nutrition",
        },
    )


@login_required
@require_POST
def delete_meal(request, pk):
    meal = get_object_or_404(Meal, pk=pk, user=request.user)
    meal.delete()
    messages.success(request, "تم حذف الوجبة.")
    return redirect("nutrition")


@login_required
def food_detail_api(request, food_id):
    """JSON: بيانات طعام محدد لتعبئة النموذج تلقائياً عبر JS."""
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])
    food = get_object_or_404(Food, pk=food_id)
    return JsonResponse({
        "id": food.id,
        "name": food.name,
        "name_en": food.name_en or food.name,
        "name_fr": food.name_fr or food.name,
        "calories": food.calories,
        "protein": str(food.protein),
        "carbs": str(food.carbs),
        "fat": str(food.fat),
        "sugar": str(food.sugar),
        "fiber": str(food.fiber),
        "sodium_mg": food.sodium_mg,
    })


# ---------------------------------------------------------------------------
# Workouts + Log
# ---------------------------------------------------------------------------

@login_required
def workouts(request):
    ensure_seed_data()
    query = request.GET.get("q", "").strip()
    equipment = request.GET.get("equipment", "").strip()
    muscle = request.GET.get("muscle", "").strip()
    exercises = Exercise.objects.all().order_by("name", "id")
    if query:
        exercises = exercises.filter(
            Q(name__icontains=query)
            | Q(name_ar__icontains=query)
            | Q(name_fr__icontains=query)
            | Q(target_muscles__icontains=query)
            | Q(target_muscles_en__icontains=query)
            | Q(target_muscles_fr__icontains=query)
        )
    if equipment:
        exercises = exercises.filter(equipment=equipment)
    if muscle:
        exercises = exercises.filter(
            Q(target_muscles__icontains=muscle)
            | Q(target_muscles_en__icontains=muscle)
            | Q(target_muscles_fr__icontains=muscle)
        )
    programs = TrainingProgram.objects.all()
    equipment_options = Exercise.objects.order_by("equipment").values_list("equipment", flat=True).distinct()
    muscle_options = [
        {"value": "الصدر", "ar": "الصدر", "en": "Chest", "fr": "Pectoraux"},
        {"value": "الظهر", "ar": "الظهر", "en": "Back", "fr": "Dos"},
        {"value": "الأكتاف", "ar": "الأكتاف", "en": "Shoulders", "fr": "Epaules"},
        {"value": "الفخذ", "ar": "الفخذ", "en": "Thighs", "fr": "Cuisses"},
        {"value": "البطن", "ar": "البطن", "en": "Abs", "fr": "Abdominaux"},
        {"value": "البايسبس", "ar": "البايسبس", "en": "Biceps", "fr": "Biceps"},
        {"value": "الترايسبس", "ar": "الترايسبس", "en": "Triceps", "fr": "Triceps"},
        {"value": "القلب", "ar": "القلب", "en": "Cardio", "fr": "Cardio"},
    ]
    exercises_paginator = Paginator(exercises, 12)
    exercises_page = exercises_paginator.get_page(request.GET.get("ex_page"))
    return render(
        request,
        "core/workouts.html",
        {
            "exercises_page": exercises_page,
            "programs": programs,
            "query": query,
            "equipment": equipment,
            "muscle": muscle,
            "equipment_options": equipment_options,
            "muscle_options": muscle_options,
            "section": "workouts",
        },
    )


@login_required
def programs(request):
    ensure_seed_data()
    profile_obj = ensure_profile(request.user)
    health = health_summary(profile_obj)
    template_programs = TrainingProgram.objects.filter(is_template=True).order_by("-is_featured", "days_per_week")
    personal_program = TrainingProgram.objects.filter(user=request.user, is_template=False).first()

    preferred_location = "home" if profile_obj.equipment_available == "home" else "gym"
    recommended = template_programs.filter(level=profile_obj.experience_level, location=preferred_location).first()
    if recommended is None:
        recommended = template_programs.filter(location=preferred_location).first() or template_programs.first()

    if request.method == "POST":
        chosen = get_object_or_404(template_programs, pk=request.POST.get("program_id"))
        profile_obj.active_program = chosen
        profile_obj.save(update_fields=["active_program"])
        messages.success(request, "تم اعتماد البرنامج في ملفك الشخصي.")
        return redirect("programs")

    selected = profile_obj.active_program if profile_obj.active_program_id else recommended
    selected_id = request.GET.get("program")
    if selected_id:
        selected = get_object_or_404(
            TrainingProgram.objects.filter(Q(is_template=True) | Q(user=request.user)),
            pk=selected_id,
        )

    exercise_lookup = {exercise.name: exercise for exercise in Exercise.objects.filter(status="published")}
    exercise_id_lookup = {exercise.id: exercise for exercise in exercise_lookup.values()}
    plan_days = []
    if selected:
        for day in selected.weekly_schedule:
            exercises = []
            for row in day.get("exercises", []):
                if isinstance(row, dict):
                    exercise_obj = exercise_id_lookup.get(int(row.get("exercise_id", 0)))
                    sets = row.get("sets", 3)
                    reps = row.get("reps", "8-12")
                    rest_seconds = row.get("rest_seconds", 90)
                else:
                    exercise_name, sets, reps, rest_seconds = row
                    exercise_obj = exercise_lookup.get(exercise_name)
                if exercise_obj:
                    exercises.append(
                        {
                            "exercise": exercise_obj,
                            "sets": sets,
                            "reps": reps,
                            "rest_seconds": rest_seconds,
                        }
                    )
            plan_days.append({**day, "resolved_exercises": exercises})

    today = timezone.localdate()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    week_events = []
    if personal_program:
        day_by_weekday = {
            int(day.get("weekday", int(day.get("day", 1)) - 1)): day
            for day in personal_program.weekly_schedule
        }
        changes = WorkoutPlanEvent.objects.filter(
            user=request.user,
            program=personal_program,
        ).filter(
            Q(original_date__range=(week_start, week_end))
            | Q(scheduled_date__range=(week_start, week_end))
        )
        changes_by_original = {event.original_date: event for event in changes}
        represented_originals = set()
        for weekday, day in day_by_weekday.items():
            original_date = week_start + timedelta(days=weekday)
            event = changes_by_original.get(original_date)
            scheduled_date = event.scheduled_date if event else original_date
            represented_originals.add(original_date)
            week_events.append(
                {
                    "day": day,
                    "original_date": original_date,
                    "scheduled_date": scheduled_date,
                    "status": event.status if event else "scheduled",
                    "is_postponed": bool(event and event.scheduled_date != original_date),
                    "is_today": scheduled_date == today,
                }
            )
        for event in changes:
            if event.original_date in represented_originals or not (week_start <= event.scheduled_date <= week_end):
                continue
            original_day = day_by_weekday.get(event.original_date.weekday())
            if original_day:
                week_events.append(
                    {
                        "day": original_day,
                        "original_date": event.original_date,
                        "scheduled_date": event.scheduled_date,
                        "status": event.status,
                        "is_postponed": True,
                        "is_today": event.scheduled_date == today,
                    }
                )
        week_events.sort(key=lambda item: (item["scheduled_date"], item["day"].get("time", "00:00")))

    base_calories = sum(item.get("calories", 0) for item in (selected.meal_plan if selected else [])) or 1
    calorie_ratio = health["macros"]["calories"] / base_calories
    meals = []
    for item in (selected.meal_plan if selected else []):
        meals.append(
            {
                **item,
                "personal_calories": round(item.get("calories", 0) * calorie_ratio),
                "personal_protein": round(item.get("protein", 0) * calorie_ratio),
            }
        )

    first_exercise = None
    for day in plan_days:
        if day["resolved_exercises"]:
            first_exercise = day["resolved_exercises"][0]["exercise"]
            break

    return render(
        request,
        "core/programs.html",
        {
            "programs": ([personal_program] if personal_program else []) + list(template_programs),
            "personal_program": personal_program,
            "selected_program": selected,
            "recommended_program": recommended,
            "plan_days": plan_days,
            "meals": meals,
            "health": health,
            "water_target_ml": max(health["water_target_ml"], selected.daily_water_ml if selected else 0),
            "first_exercise": first_exercise,
            "week_events": week_events,
            "week_start": week_start,
            "week_end": week_end,
            "today": today,
            "exercise_catalog": list(
                Exercise.objects.filter(status="published")
                .order_by("target_muscles_en", "name")
                .values(
                    "id",
                    "name",
                    "name_ar",
                    "name_fr",
                    "equipment",
                    "target_muscles",
                    "target_muscles_en",
                    "target_muscles_fr",
                    "image_url",
                )
            ),
            "personal_plan_data": {
                "name": personal_program.name if personal_program else "خطتي الشخصية",
                "is_new": personal_program is None,
                "days_per_week": personal_program.days_per_week if personal_program else 4,
                "reminders_enabled": personal_program.reminders_enabled if personal_program else True,
                "reminder_minutes": personal_program.reminder_minutes if personal_program else 30,
                "days": personal_program.weekly_schedule if personal_program else [],
            },
            "section": "programs",
        },
    )


@login_required
@require_POST
def save_personal_plan(request):
    ensure_seed_data()
    profile_obj = ensure_profile(request.user)
    try:
        payload = json.loads(request.POST.get("plan_payload", "{}"))
        name = str(payload.get("name", "")).strip()[:140] or "خطتي الشخصية"
        days = payload.get("days", [])
        days_per_week = int(payload.get("days_per_week", len(days)))
        reminder_minutes = int(payload.get("reminder_minutes", 30))
        reminders_enabled = bool(payload.get("reminders_enabled", True))
    except (TypeError, ValueError, json.JSONDecodeError):
        messages.error(request, "تعذر قراءة الخطة. أعد المحاولة.")
        return redirect("programs")

    if not 1 <= days_per_week <= 7 or len(days) != days_per_week:
        messages.error(request, "اختر من يوم واحد إلى 7 أيام تدريب وأكمل بيانات كل يوم.")
        return redirect("programs")
    if not 0 <= reminder_minutes <= 1440:
        messages.error(request, "وقت التذكير يجب أن يكون بين لحظة التمرين و24 ساعة قبله.")
        return redirect("programs")

    exercise_ids = set()
    cleaned_days = []
    used_weekdays = set()
    try:
        for position, day in enumerate(days, start=1):
            weekday = int(day.get("weekday"))
            if weekday not in range(7) or weekday in used_weekdays:
                raise ValueError("duplicate weekday")
            used_weekdays.add(weekday)
            workout_time = datetime.strptime(str(day.get("time", "")), "%H:%M").strftime("%H:%M")
            title = str(day.get("title", "")).strip()[:160]
            focus = str(day.get("focus", "")).strip()[:180]
            if not title:
                raise ValueError("missing title")
            cleaned_exercises = []
            day_exercises = day.get("exercises", [])
            if not 1 <= len(day_exercises) <= 30:
                raise ValueError("invalid exercise count")
            used_exercises = set()
            for exercise_row in day_exercises:
                exercise_id = int(exercise_row.get("exercise_id"))
                if exercise_id in used_exercises:
                    raise ValueError("duplicate exercise")
                used_exercises.add(exercise_id)
                sets = int(exercise_row.get("sets", 3))
                reps = str(exercise_row.get("reps", "8-12")).strip()[:30]
                rest_seconds = int(exercise_row.get("rest_seconds", 90))
                if not 1 <= sets <= 20 or not reps or not 0 <= rest_seconds <= 900:
                    raise ValueError("invalid exercise prescription")
                exercise_ids.add(exercise_id)
                cleaned_exercises.append(
                    {
                        "exercise_id": exercise_id,
                        "sets": sets,
                        "reps": reps,
                        "rest_seconds": rest_seconds,
                    }
                )
            cleaned_days.append(
                {
                    "day": weekday + 1,
                    "weekday": weekday,
                    "time": workout_time,
                    "title_ar": title,
                    "title_en": title,
                    "title_fr": title,
                    "focus_ar": focus,
                    "focus_en": focus,
                    "focus_fr": focus,
                    "exercises": cleaned_exercises,
                }
            )
    except (TypeError, ValueError, AttributeError):
        messages.error(request, "راجع أيام الخطة: اختر يومًا مختلفًا، وقتًا، وتمرينًا واحدًا على الأقل لكل حصة.")
        return redirect("programs")

    exercises = list(Exercise.objects.filter(id__in=exercise_ids, status="published"))
    if len(exercises) != len(exercise_ids):
        messages.error(request, "تحتوي الخطة على تمرين غير متاح. اختر التمارين مجددًا.")
        return redirect("programs")

    program = TrainingProgram.objects.filter(user=request.user, is_template=False).first()
    if program is None:
        program = TrainingProgram(
            user=request.user,
            is_template=False,
            name=name,
            goal=profile_obj.goal,
            description="خطة أسبوعية شخصية قابلة للتعديل والتأجيل.",
        )
    program.name = name
    program.name_en = name
    program.name_fr = name
    program.goal = profile_obj.goal
    program.goal_en = profile_obj.goal
    program.goal_fr = profile_obj.goal
    program.description = "خطة أسبوعية شخصية قابلة للتعديل والتأجيل."
    program.description_en = "Your flexible personal weekly training plan."
    program.description_fr = "Votre programme hebdomadaire personnel et flexible."
    program.level = profile_obj.experience_level
    program.location = "home" if profile_obj.equipment_available == "home" else "gym"
    program.days_per_week = days_per_week
    program.weekly_schedule = cleaned_days
    program.reminders_enabled = reminders_enabled
    program.reminder_minutes = reminder_minutes
    program.image_url = exercises[0].image_url if exercises else ""
    program.save()
    program.exercises.set(exercises)
    profile_obj.active_program = program
    profile_obj.save(update_fields=["active_program"])
    week_start = timezone.localdate() - timedelta(days=timezone.localdate().weekday())
    WorkoutPlanEvent.objects.filter(
        user=request.user,
        program=program,
        original_date__gte=week_start,
    ).delete()
    messages.success(request, "حُفظت خطتك الشخصية وأصبحت خطة تمرينك النشطة.")
    return redirect("programs")


@login_required
@require_POST
def update_plan_event(request):
    program = get_object_or_404(
        TrainingProgram,
        pk=request.POST.get("program_id"),
        user=request.user,
        is_template=False,
    )
    try:
        original_date = datetime.strptime(request.POST.get("original_date", ""), "%Y-%m-%d").date()
        action = request.POST.get("action")
        existing = WorkoutPlanEvent.objects.filter(
            user=request.user,
            program=program,
            original_date=original_date,
        ).first()
        scheduled_date = existing.scheduled_date if existing else original_date
        if action == "postpone":
            scheduled_date = datetime.strptime(request.POST.get("scheduled_date", ""), "%Y-%m-%d").date()
            if scheduled_date < timezone.localdate() or abs((scheduled_date - original_date).days) > 28:
                raise ValueError("invalid postponement")
            status = "postponed"
            success_message = "تم تأجيل هذه الحصة فقط؛ خطتك الأسبوعية الأساسية لم تتغير."
        elif action in {"completed", "skipped"}:
            status = action
            success_message = "أحسنت! تم تعليم الحصة كمكتملة." if action == "completed" else "سُجّلت الحصة كفائتة لهذا الأسبوع فقط."
        elif action == "reset":
            if existing:
                existing.delete()
            messages.success(request, "عادت الحصة إلى موعدها الأسبوعي الأصلي.")
            return redirect("programs")
        else:
            raise ValueError("invalid action")
    except (TypeError, ValueError):
        messages.error(request, "تعذر تحديث الحصة. راجع التاريخ وحاول مجددًا.")
        return redirect("programs")

    WorkoutPlanEvent.objects.update_or_create(
        user=request.user,
        program=program,
        original_date=original_date,
        defaults={"scheduled_date": scheduled_date, "status": status},
    )
    messages.success(request, success_message)
    return redirect("programs")


@login_required
def workout_log(request):
    ensure_seed_data()
    if request.method == "POST":
        form = WorkoutLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            if log.exercise and not log.exercise_name:
                log.exercise_name = log.exercise.name
            log.save()
            # تحديث تتبع الأجهزة + تطوير الـ best_weight بدل استبدالها دائماً
            if log.exercise_name:
                existing = MachineProgress.objects.filter(
                    user=request.user, machine_name=log.exercise_name
                ).first()
                best = max(float(log.weight_kg), float(existing.best_weight) if existing else 0)
                MachineProgress.objects.update_or_create(
                    user=request.user,
                    exercise=log.exercise,
                    defaults={
                        "machine_name": log.exercise_name,
                        "last_weight": log.weight_kg,
                        "best_weight": best,
                        "suggested_next_weight": suggested_weight_for_log(log),
                        "last_used_at": log.date,
                    },
                )
            is_new_record = update_personal_record(log)
            update_streak(ensure_profile(request.user))
            unlocked = check_achievements(request.user)
            if unlocked:
                messages.success(request, "🎉 فتحت إنجازاً جديداً: " + "، ".join(unlocked))
            messages.success(request, "تم تسجيل التمرين.")
            if is_new_record:
                messages.success(request, "رقم شخصي جديد! تم تحديث أفضل وزن تلقائيًا.")
            return redirect("workout_log")
    else:
        initial = {"exercise": request.GET.get("exercise")} if request.GET.get("exercise") else None
        form = WorkoutLogForm(initial=initial)
    logs = WorkoutLog.objects.filter(user=request.user)
    machines = MachineProgress.objects.filter(user=request.user).select_related("exercise").order_by("machine_name")
    logs_paginator = Paginator(logs, 10)
    logs_page = logs_paginator.get_page(request.GET.get("log_page"))
    return render(
        request,
        "core/workout_log.html",
        {"form": form, "logs_page": logs_page, "machines": machines, "section": "log"},
    )


# ---------------------------------------------------------------------------
# Progress + Personal Records
# ---------------------------------------------------------------------------

@login_required
def progress(request):
    profile_obj = ensure_profile(request.user)
    if request.method == "POST":
        form = BodyMeasurementForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            profile_obj.weight_kg = item.weight_kg
            if item.body_fat is not None:
                profile_obj.body_fat = item.body_fat
            profile_obj.save()
            update_streak(profile_obj)
            messages.success(request, "تم حفظ القياس.")
            return redirect("progress")
    else:
        form = BodyMeasurementForm(initial={"weight_kg": profile_obj.weight_kg, "body_fat": profile_obj.body_fat})
    measurements = BodyMeasurement.objects.filter(user=request.user)
    records = PersonalRecord.objects.filter(user=request.user).select_related("exercise")
    story = progress_story(request.user)
    comparison_scans = BodyScan.objects.filter(user=request.user).order_by("-created_at")[:2]
    return render(
        request,
        "core/progress.html",
        {
            "form": form,
            "measurements": measurements,
            "records": records,
            "story": story,
            "comparison_scans": comparison_scans,
            "section": "progress",
        },
    )


@login_required
def personal_records(request):
    """إدارة الأرقام القياسية مع form إضافة وحذف."""
    if request.method == "POST":
        action = request.POST.get("action", "add")
        if action == "delete":
            pk = request.POST.get("pk")
            record = get_object_or_404(PersonalRecord, pk=pk, user=request.user)
            record.delete()
            messages.success(request, "تم حذف الرقم القياسي.")
            return redirect("personal_records")
        form = PersonalRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.user = request.user
            record.title = record.exercise.name
            if record.record_type == "max_reps":
                record.value = f"{record.reps} reps @ {record.weight_kg or 0} kg"
            elif record.record_type == "best_volume":
                volume = float(record.weight_kg or 0) * record.reps
                record.value = f"{volume:g} kg volume"
            else:
                record.value = f"{record.weight_kg or 0} kg x {record.reps}"
            record.is_automatic = False
            record.save()
            messages.success(request, "تمت إضافة الرقم القياسي.")
            return redirect("personal_records")
    else:
        form = PersonalRecordForm()
    records = PersonalRecord.objects.filter(user=request.user).select_related("exercise")
    return render(
        request,
        "core/personal_records.html",
        {"form": form, "records": records, "section": "records"},
    )


@login_required
def body_scan(request):
    profile_obj = ensure_profile(request.user)
    if request.method == "POST":
        form = BodyScanForm(request.POST, request.FILES)
        if form.is_valid():
            scan = form.save(commit=False)
            scan.user = request.user
            analysis = analyze_body_profile(profile_obj, request.user)
            for field, value in analysis.items():
                setattr(scan, field, value)
            scan.save()
            messages.success(request, "تم حفظ المسح وإنشاء خطة التحسين.")
            return redirect(f"{reverse('body_scan')}?scan={scan.pk}")
    else:
        form = BodyScanForm()

    scans = BodyScan.objects.filter(user=request.user).order_by("-created_at")
    selected_scan = None
    if request.GET.get("scan"):
        selected_scan = get_object_or_404(scans, pk=request.GET.get("scan"))
    elif scans.exists():
        selected_scan = scans.first()
    return render(
        request,
        "core/body_scan.html",
        {
            "form": form,
            "scan": selected_scan,
            "scans": scans[:8],
            "profile": profile_obj,
            "section": "body_scan",
        },
    )


# ---------------------------------------------------------------------------
# Health (BMI, BMR, TDEE, Macros)
# ---------------------------------------------------------------------------

@login_required
def health(request):
    profile_obj = ensure_profile(request.user)
    health = health_summary(profile_obj)
    today = timezone.localdate()
    today_calories = (
        Meal.objects.filter(user=request.user, date=today)
        .aggregate(total=Sum("calories"))["total"] or 0
    )
    remaining = health["macros"]["calories"] - today_calories
    return render(
        request,
        "core/health.html",
        {
            "profile": profile_obj,
            "health": health,
            "today_calories": today_calories,
            "remaining_calories": remaining,
            "section": "health",
        },
    )


# ---------------------------------------------------------------------------
# Trackers (water / sleep)
# ---------------------------------------------------------------------------

@login_required
def water(request):
    if request.method == "POST":
        form = WaterLogForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            update_streak(ensure_profile(request.user))
            return redirect("water")
    else:
        form = WaterLogForm(initial={"date": timezone.localdate(), "amount_ml": 250})
    logs = WaterLog.objects.filter(user=request.user)
    total = logs.filter(date=timezone.localdate()).aggregate(total=Sum("amount_ml"))["total"] or 0
    target_ml = int(float(ensure_profile(request.user).weight_kg) * 35)
    return render(
        request,
        "core/tracker.html",
        {
            "title": "تتبع الماء",
            "form": form,
            "logs": logs,
            "total": total,
            "unit": "ml",
            "target": target_ml,
            "section": "water",
            "tracker_kind": "water",
        },
    )


@login_required
def sleep(request):
    if request.method == "POST":
        form = SleepLogForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = request.user
            item.save()
            update_streak(ensure_profile(request.user))
            return redirect("sleep")
    else:
        form = SleepLogForm(initial={"date": timezone.localdate(), "hours": 7.5, "quality": 80})
    logs = SleepLog.objects.filter(user=request.user)
    return render(
        request,
        "core/tracker.html",
        {"title": "تتبع النوم", "form": form, "logs": logs, "section": "sleep", "tracker_kind": "sleep"},
    )


# ---------------------------------------------------------------------------
# Goals
# ---------------------------------------------------------------------------

@login_required
def goals(request):
    if request.method == "POST":
        action = request.POST.get("action", "add")
        if action == "delete":
            pk = request.POST.get("pk")
            goal = get_object_or_404(Goal, pk=pk, user=request.user)
            goal.delete()
            messages.success(request, "تم حذف الهدف.")
            return redirect("goals")
        form = GoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.user = request.user
            goal.save()
            messages.success(request, "تمت إضافة الهدف.")
            return redirect("goals")
    else:
        form = GoalForm()
    items = Goal.objects.filter(user=request.user)
    # إثراء كل هدف بنسبة التقدّم
    enriched = []
    for goal in items:
        target = float(goal.target_value) or 1
        current = float(goal.current_value)
        progress = min(max((current / target) * 100, 0), 100)
        goal.progress_pct = round(progress)
        enriched.append(goal)
    return render(request, "core/goals.html", {"form": form, "items": enriched, "section": "goals"})


@login_required
@require_POST
def goal_update_progress(request, pk):
    """تحديث القيمة الحالية لهدف (AJAX أو POST عادي)."""
    goal = get_object_or_404(Goal, pk=pk, user=request.user)
    try:
        new_value = float(request.POST.get("current_value"))
    except (TypeError, ValueError):
        new_value = goal.current_value
    goal.current_value = new_value
    goal.save(update_fields=["current_value"])
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        target = float(goal.target_value) or 1
        progress = min(max((new_value / target) * 100, 0), 100)
        return JsonResponse({"ok": True, "current": new_value, "progress": round(progress)})
    messages.success(request, "تم تحديث التقدم.")
    return redirect("goals")


# ---------------------------------------------------------------------------
# Community (posts + comments + likes)
# ---------------------------------------------------------------------------

@login_required
def community(request):
    if request.method == "POST" and request.POST.get("form_type") == "comment":
        post = get_object_or_404(CommunityPost, pk=request.POST.get("post_id"), status="published")
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.user = request.user
            comment.post = post
            comment.save()
            messages.success(request, "تمت إضافة التعليق.")
        return redirect("community")

    if request.method == "POST":
        form = CommunityPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            update_streak(ensure_profile(request.user))
            messages.success(request, "تم نشر المنشور.")
            return redirect("community")
    else:
        form = CommunityPostForm()

    posts = CommunityPost.objects.filter(status="published").select_related("user").prefetch_related(
        "comments__user", "likes__user"
    )
    posts_paginator = Paginator(posts, 9)
    posts_page = posts_paginator.get_page(request.GET.get("page"))

    # قائمة المستخدمين الأكثر نشاطاً (leaderboard بسيط)
    leaderboard = (
        Profile.objects.filter(current_streak__gt=0)
        .order_by("-xp")[:5]
    )

    # المنشورات التي أحبّها المستخدم الحالي (لإظهار حالة الزر)
    liked_post_ids = set(
        Like.objects.filter(user=request.user, post__in=posts_page.object_list)
        .values_list("post_id", flat=True)
    )

    comment_form = CommentForm()
    return render(
        request,
        "core/community.html",
        {
            "form": form,
            "comment_form": comment_form,
            "posts_page": posts_page,
            "leaderboard": leaderboard,
            "liked_post_ids": liked_post_ids,
            "section": "community",
        },
    )


@login_required
@require_POST
def toggle_like(request, post_id):
    """تبديل حالة الإعجاب لمنشور. يدعم AJAX والـ POST العادي."""
    post = get_object_or_404(CommunityPost, pk=post_id, status="published")
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
        update_streak(ensure_profile(request.user))
    total_likes = post.likes.count()
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "liked": liked, "count": total_likes})
    return redirect("community")


# ---------------------------------------------------------------------------
# Calendar (سجل يومي شامل)
# ---------------------------------------------------------------------------

@login_required
def calendar_view(request):
    """عرض شهري: قائمة الأيام التي فيها أي نشاط + تفاصيل اليوم المختار."""
    today = timezone.localdate()
    selected_date_str = request.GET.get("date")
    try:
        selected_date = timezone.datetime.strptime(selected_date_str, "%Y-%m-%d").date() if selected_date_str else today
    except ValueError:
        selected_date = today

    # آخر 30 يوم: حدّد الأيام النشطة لرسم تقويم مصغّر
    start = today - timedelta(days=29)
    activity_days = set()
    for model in (WorkoutLog, Meal, WaterLog, SleepLog):
        for d in model.objects.filter(user=request.user, date__gte=start).values_list("date", flat=True):
            activity_days.add(d)

    days = []
    for i in range(30):
        d = start + timedelta(days=i)
        days.append({"date": d, "active": d in activity_days, "is_today": d == today})

    summary = day_summary(request.user, selected_date)
    return render(
        request,
        "core/calendar.html",
        {"days": days, "selected_date": selected_date, "summary": summary, "section": "calendar"},
    )


# ---------------------------------------------------------------------------
# AI Food Scanner
# ---------------------------------------------------------------------------

@login_required
def food_scanner(request):
    scan = None
    result_form = None

    if request.method == "POST":
        action = request.POST.get("action", "analyze")

        if action == "save_api_key":
            api_key = request.POST.get("api_key", "").strip()
            if not request.user.is_staff:
                messages.error(request, "إدارة مفتاح التحليل متاحة للمشرف فقط.")
            elif not settings.DEBUG:
                messages.error(request, "حفظ المفتاح من الواجهة متاح فقط في وضع التطوير.")
            elif not api_key.startswith("nvapi-"):
                messages.error(request, "مفتاح NVIDIA غير صالح.")
            else:
                save_local_env_value("NVIDIA_API_KEY", api_key)
                messages.success(request, "تم حفظ مفتاح NVIDIA محلياً. يمكنك التحليل الآن.")
            return redirect("food_scanner")

        if action == "add_to_today":
            scan = get_object_or_404(FoodScan, pk=request.POST.get("scan_id"), user=request.user)
            result_form = FoodScanResultForm(request.POST, instance=scan)
            if result_form.is_valid():
                scan = result_form.save(commit=False)
                scan.user = request.user
                scan.save()
                Meal.objects.create(
                    user=request.user,
                    name=scan.detected_foods or "وجبة مصورة",
                    meal_type="snack",
                    date=timezone.localdate(),
                    calories=scan.calories,
                    protein=scan.protein,
                    carbs=scan.carbs,
                    fat=scan.fat,
                    notes=f"AI Food Scanner · accuracy {scan.accuracy}% · quantity {scan.quantity}",
                )
                update_streak(ensure_profile(request.user))
                unlocked = check_achievements(request.user)
                if unlocked:
                    messages.success(request, "فتحت إنجازاً جديداً: " + "، ".join(unlocked))
                messages.success(request, "تمت إضافة الوجبة إلى اليوم.")
                return redirect("nutrition")

        else:
            image_form = FoodScanImageForm(request.POST, request.FILES)
            if image_form.is_valid():
                image_file = image_form.cleaned_data["image"]
                analysis, error_message = analyze_food_image(image_file)
                if error_message:
                    messages.warning(request, error_message)
                else:
                    scan = FoodScan(user=request.user, image=image_file, quantity=1)
                    for field, value in analysis.items():
                        setattr(scan, field, value)
                    scan.save()
                    result_form = FoodScanResultForm(instance=scan)
                    messages.success(request, "تم تحليل الوجبة. راجع القيم قبل إضافتها.")
            else:
                messages.error(request, "اختر صورة واضحة للوجبة.")
    else:
        image_form = FoodScanImageForm()

    if scan and result_form is None:
        result_form = FoodScanResultForm(instance=scan)

    latest_scans = FoodScan.objects.filter(user=request.user).order_by("-created_at")[:4]
    return render(
        request,
        "core/food_scanner.html",
        {
            "image_form": FoodScanImageForm(),
            "result_form": result_form,
            "scan": scan,
            "latest_scans": latest_scans,
            "api_ready": nvidia_api_key_configured(),
            "section": "nutrition",
        },
    )


# ---------------------------------------------------------------------------
# Feature pages (صفحات معلوماتية ثابتة)
# ---------------------------------------------------------------------------

FEATURE_PAGES = {
    "programs": ("برامج التدريب", "برامج تلقائية حسب الهدف والمستوى: مبتدئ، متوسط، محترف، Home أو Gym."),
    "machines": ("تتبع أوزان الأجهزة", "آخر وزن، أفضل وزن، الوزن المقترح للحصة القادمة وتاريخ آخر استخدام."),
    "food-scanner": ("AI Food Scanner", "تصوير الوجبة، تحليل العناصر، تعديل الكمية، وإضافة الوجبة إلى اليوم."),
    "body-scan": ("AI Body Scan", "تحليل الجسم، نسبة الدهون، العضلات الضعيفة والقوية، والتناسق."),
    "coach": ("AI Coach", "مساعد ذكي للتغذية، التمارين، المكملات وتحليل الوجبات."),
    "notifications": ("الإشعارات", "وقت الأكل، التمرين، شرب الماء، النوم وقياس الوزن."),
    "gamification": ("Gamification", "XP، levels، coins، badges، تحديات أسبوعية و leaderboard."),
    "premium": ("Premium", "AI غير محدود، تحليل صور غير محدود، برامج احترافية وتقارير PDF."),
    "admin-panel": ("Admin Panel", "إدارة المستخدمين، التمارين، الأطعمة، الفيديوهات، الاشتراكات والإحصائيات."),
    "future": ("ميزات مستقبلية", "تطبيقات الهاتف، الساعات الذكية، متجر مكملات، offline، أوامر صوتية ومزامنة."),
}


@login_required
def feature_page(request, slug):
    if slug == "food-scanner":
        return food_scanner(request)
    if slug == "body-scan":
        return redirect("body_scan")
    if slug == "programs":
        return redirect("programs")
    if slug == "machines":
        return redirect("workout_log")
    if slug == "records":
        return redirect("personal_records")
    title, description = FEATURE_PAGES.get(slug, ("ميزة غير موجودة", "هذه الصفحة جاهزة للتوسعة."))
    return render(
        request,
        "core/feature.html",
        {"slug": slug, "title": title, "description": description, "section": slug},
    )


# ---------------------------------------------------------------------------
# Achievements (قائمة شاملة)
# ---------------------------------------------------------------------------

@login_required
def achievements_view(request):
    profile_obj = ensure_profile(request.user)
    unlocked_ids = set(
        UserAchievement.objects.filter(user=request.user).values_list("achievement_id", flat=True)
    )
    all_achievements = Achievement.objects.all()
    for a in all_achievements:
        a.is_unlocked = a.id in unlocked_ids
    return render(
        request,
        "core/achievements.html",
        {"profile": profile_obj, "achievements": all_achievements, "section": "achievements"},
    )
