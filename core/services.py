"""منطق الأعمال المشترك بين views والإشارات (signals).

يحتوي على حسابات صحية، إدارة Streak، فتح الإنجازات تلقائياً، وحساب
أهداف اليوم. فصل المنطق هنا يسهّل اختباره وإعادة استخدامه في الـ REST API.
"""
import base64
import json
import os
from collections import Counter
from datetime import timedelta
from decimal import Decimal
from urllib import error, request

from django.conf import settings
from django.db.models import Sum
from django.utils import timezone

from .models import (
    Achievement,
    BodyMeasurement,
    Meal,
    PersonalRecord,
    SleepLog,
    UserAchievement,
    WaterLog,
    WorkoutLog,
)


# ---------------------------------------------------------------------------
# Health calculators: BMI, BMR (Mifflin-St Jeor), TDEE, Macros
# ---------------------------------------------------------------------------

ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
    # Legacy values are retained for profiles created before fixed choices.
    "خامل": 1.2,
    "خفيف": 1.375,
    "متوسط": 1.55,
    "نشط": 1.725,
    "عالي جداً": 1.9,
}


def _to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def calculate_bmi(weight_kg, height_cm):
    """مؤشر كتلة الجسم (kg / m^2)."""
    height_m = _to_float(height_cm) / 100
    if height_m <= 0:
        return 0.0
    return round(_to_float(weight_kg) / (height_m ** 2), 1)


def bmi_category(bmi):
    """تصنيف BMI حسب منظمة الصحة العالمية."""
    if bmi <= 0:
        return "—"
    if bmi < 18.5:
        return "نحافة"
    if bmi < 25:
        return "وزن طبيعي"
    if bmi < 30:
        return "زيادة وزن"
    return "سمنة"


def calculate_bmr(profile):
    """معادلة Mifflin-St Jeor للاحتياج الأساسي من السعرات."""
    weight = _to_float(profile.weight_kg)
    height = _to_float(profile.height_cm)
    age = float(profile.age or 25)
    if profile.gender == "female":
        base = 10 * weight + 6.25 * height - 5 * age - 161
    else:
        # ذكر أو أي قيمة أخرى افتراضياً لمعادلة الرجال
        base = 10 * weight + 6.25 * height - 5 * age + 5
    return round(base)


def activity_factor(profile):
    """معامل النشاط انطلاقاً من حقل daily_activity."""
    return ACTIVITY_FACTORS.get(profile.daily_activity, 1.55)


def calculate_tdee(profile):
    """إجمالي الاستهلاك اليومي = BMR × معامل النشاط."""
    return round(calculate_bmr(profile) * activity_factor(profile))


def calculate_macros(tdee, goal=""):
    """تقسيم السعرات إلى بروتين/كارب/دهون حسب الهدف.

    يعيد dict بالنسب بالغرام: {protein, carbs, fat, calories}.
    يخفّض السعرات قليلاً عند هدف خسارة الدهون ويرفعها عند التضخيم.
    """
    goal_text = (goal or "").lower()
    if "دهون" in goal_text or "loss" in goal_text or "خسارة" in goal_text:
        calories = round(tdee * 0.85)  # عجز 15%
        protein_ratio, carb_ratio, fat_ratio = 0.40, 0.35, 0.25
    elif "كتلة" in goal_text or "bulk" in goal_text or "تضخيم" in goal_text:
        calories = round(tdee * 1.10)  # فائض 10%
        protein_ratio, carb_ratio, fat_ratio = 0.30, 0.45, 0.25
    else:
        calories = tdee
        protein_ratio, carb_ratio, fat_ratio = 0.30, 0.40, 0.30

    # كل غرام: بروتين 4kcal، كارب 4kcal، دهون 9kcal
    return {
        "calories": calories,
        "protein": round(calories * protein_ratio / 4),
        "carbs": round(calories * carb_ratio / 4),
        "fat": round(calories * fat_ratio / 9),
    }


def health_summary(profile):
    """تجميع كل الحسابات الصحية في dict واحد للقالب/API."""
    bmi = calculate_bmi(profile.weight_kg, profile.height_cm)
    bmr = calculate_bmr(profile)
    tdee = calculate_tdee(profile)
    macros = calculate_macros(tdee, profile.goal)
    # احتياج الماء اليومي (35 مل لكل كغ وزن)
    water_target_ml = round(_to_float(profile.weight_kg) * 35)
    return {
        "bmi": bmi,
        "bmi_category": bmi_category(bmi),
        "bmr": bmr,
        "tdee": tdee,
        "macros": macros,
        "water_target_ml": water_target_ml,
        "water_target_l": round(water_target_ml / 1000, 2),
        "activity_factor": activity_factor(profile),
    }


def analyze_body_profile(profile, user):
    """Return a conservative body assessment from profile and training data.

    This deliberately avoids pretending that a single photo can provide a medical
    diagnosis. The uploaded image is kept as a progress reference while the
    estimate is calculated from the user's measurements and training balance.
    """
    bmi = calculate_bmi(profile.weight_kg, profile.height_cm)
    if profile.body_fat is not None:
        body_fat = _to_float(profile.body_fat)
    else:
        sex_factor = 1 if profile.gender == "male" else 0
        body_fat = 1.20 * bmi + 0.23 * float(profile.age or 25) - 10.8 * sex_factor - 5.4
    body_fat = round(min(max(body_fat, 5), 55), 1)

    recent_logs = WorkoutLog.objects.filter(user=user).select_related("exercise")[:80]
    muscle_counts = Counter()
    for log in recent_logs:
        muscles = log.exercise.target_muscles if log.exercise else ""
        for muscle in str(muscles).replace("،", ",").split(","):
            clean = muscle.strip()
            if clean:
                muscle_counts[clean] += 1

    if muscle_counts:
        ranked = muscle_counts.most_common()
        strong = "، ".join(name for name, _ in ranked[:2])
        trained = {name for name, _ in ranked}
        core_groups = ["الصدر", "الظهر", "الأكتاف", "الفخذ والأرداف", "البطن والجذع"]
        weak_candidates = [name for name in core_groups if name not in trained]
        weak = "، ".join(weak_candidates[:2] or [name for name, _ in ranked[-2:]])
        balance_penalty = max(ranked[0][1] - ranked[-1][1], 0)
        symmetry = max(70, min(96, 91 - balance_penalty))
    else:
        strong = "توازن عام - يحتاج بيانات تدريب أكثر"
        weak = "الجذع والظهر - نقطة بداية مقترحة"
        symmetry = 84

    latest = BodyMeasurement.objects.filter(user=user).first()
    if latest and latest.waist_cm and latest.chest_cm:
        ratio = _to_float(latest.waist_cm) / max(_to_float(latest.chest_cm), 1)
        symmetry += 2 if 0.70 <= ratio <= 0.90 else -2
    symmetry = max(65, min(symmetry, 98))

    plan = (
        f"ركّز مرتين أسبوعيًا على {weak}. استخدم تقدمًا تدريجيًا صغيرًا في الأوزان، "
        "وحافظ على يوم تعافٍ بين الحصص الثقيلة. أعد المسح بعد 4 أسابيع بنفس الإضاءة "
        "والمسافة، وسجّل قياس الخصر والوزن لمقارنة أدق."
    )
    return {
        "body_fat_estimate": body_fat,
        "weak_muscles": weak,
        "strong_muscles": strong,
        "symmetry_score": symmetry,
        "improvement_plan": plan,
    }


def update_personal_record(log):
    """Create or improve the automatic max-weight record for a workout log."""
    if not log.exercise or _to_float(log.weight_kg) <= 0:
        return False
    record = PersonalRecord.objects.filter(
        user=log.user,
        exercise=log.exercise,
        record_type="max_weight",
    ).order_by("-weight_kg", "-achieved_at").first()
    if record and _to_float(record.weight_kg) >= _to_float(log.weight_kg):
        return False
    if record is None:
        record = PersonalRecord(
            user=log.user,
            exercise=log.exercise,
            record_type="max_weight",
            is_automatic=True,
        )
    record.title = log.exercise.name
    record.weight_kg = log.weight_kg
    record.reps = log.reps
    record.value = f"{log.weight_kg} kg x {log.reps}"
    record.achieved_at = log.date
    record.is_automatic = True
    record.save()
    return True


def suggested_weight_for_log(log):
    """Suggest the next load from recent performance and practical plate steps."""
    current = Decimal(str(log.weight_kg or 0))
    if current <= 0 or not log.exercise:
        return current

    previous = list(
        WorkoutLog.objects.filter(user=log.user, exercise=log.exercise)
        .exclude(pk=log.pk)
        .order_by("-date", "-id")[:3]
    )
    target_reps = 10
    recent_reps = [log.reps, *[item.reps for item in previous]]
    consistent = len(recent_reps) >= 2 and all(reps >= target_reps for reps in recent_reps[:2])

    if current < 20:
        step = Decimal("1")
    elif current < 60:
        step = Decimal("2.5")
    else:
        step = Decimal("5")

    if consistent:
        suggestion = current + step
    elif log.reps < 6:
        suggestion = max(current - step, Decimal("0"))
    else:
        suggestion = current
    return suggestion.quantize(Decimal("0.1"))


# ---------------------------------------------------------------------------
# AI Food Scanner (NVIDIA/OpenAI-compatible vision endpoint)
# ---------------------------------------------------------------------------

FOOD_SCAN_PROMPT = """
أنت خبير متخصص في التعرف على الأطعمة وتحليل القيم الغذائية.

حلل صورة الوجبة. يجب أن يكون ردك كائن JSON واحداً فقط، من دون Markdown أو شرح أو نص قبل/بعد الكائن.
استخدم المفاتيح التالية:
detected_foods: string
calories: integer
protein: number
carbs: number
fat: number
sugar: number
fiber: number
sodium_mg: integer
accuracy: integer من 0 إلى 100
إذا لم تكن متأكداً، أعط تقديراً محافظاً وخفّض accuracy.
"""


def _extract_json_object(content):
    """Extract the first JSON object from common chat-completion content shapes."""
    required_fields = {"detected_foods", "calories", "protein", "carbs", "fat"}
    if isinstance(content, dict) and required_fields.intersection(content):
        return content

    if isinstance(content, list):
        content = "".join(
            str(part.get("text", "")) if isinstance(part, dict) else str(part)
            for part in content
        )
    elif isinstance(content, dict):
        content = content.get("text") or content.get("content") or ""

    if not isinstance(content, str):
        raise ValueError("لم يرجع نموذج الذكاء الاصطناعي JSON صالحاً.")

    decoder = json.JSONDecoder()
    for index, character in enumerate(content):
        if character != "{":
            continue
        try:
            parsed, _ = decoder.raw_decode(content[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    raise ValueError("لم يرجع نموذج الذكاء الاصطناعي JSON صالحاً.")


def _decimal_value(value, default="0"):
    try:
        return Decimal(str(value))
    except Exception:
        return Decimal(default)


def normalize_food_scan_result(data):
    return {
        "detected_foods": str(data.get("detected_foods") or "وجبة مصورة")[:255],
        "calories": max(int(float(data.get("calories") or 0)), 0),
        "protein": _decimal_value(data.get("protein")),
        "carbs": _decimal_value(data.get("carbs")),
        "fat": _decimal_value(data.get("fat")),
        "sugar": _decimal_value(data.get("sugar")),
        "fiber": _decimal_value(data.get("fiber")),
        "sodium_mg": max(int(float(data.get("sodium_mg") or 0)), 0),
        "accuracy": min(max(int(float(data.get("accuracy") or 70)), 0), 100),
    }


def _env_value(name, default=""):
    value = os.getenv(name)
    if value:
        return value

    env_file = settings.BASE_DIR / ".env"
    if not env_file.exists():
        return default

    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, raw_value = line.split("=", 1)
        if key.strip() == name:
            return raw_value.strip().strip('"').strip("'")
    return default


def nvidia_api_key_configured():
    return bool(_env_value("NVIDIA_API_KEY"))


def save_local_env_value(name, value):
    allowed_names = {"NVIDIA_API_KEY"}
    if name not in allowed_names:
        raise ValueError("اسم متغير البيئة غير مسموح.")

    env_file = settings.BASE_DIR / ".env"
    lines = []
    found = False
    if env_file.exists():
        lines = env_file.read_text(encoding="utf-8").splitlines()

    next_lines = []
    for line in lines:
        if line.strip().startswith(f"{name}="):
            next_lines.append(f"{name}={value}")
            found = True
        else:
            next_lines.append(line)

    if not found:
        next_lines.append(f"{name}={value}")

    env_file.write_text("\n".join(next_lines) + "\n", encoding="utf-8")
    os.environ[name] = value


def analyze_food_image(image_file):
    """تحليل صورة وجبة عبر NVIDIA NIM Vision. يعيد (data, error_message)."""
    api_key = _env_value("NVIDIA_API_KEY")
    if not api_key:
        return {}, "NVIDIA_API_KEY غير موجود في ملف .env."

    endpoint = _env_value("NVIDIA_API_BASE_URL", "https://integrate.api.nvidia.com/v1/chat/completions")
    model = _env_value("NVIDIA_VISION_MODEL", "nvidia/llama-3.1-nemotron-nano-vl-8b-v1")
    image_bytes = image_file.read()
    image_file.seek(0)
    content_type = getattr(image_file, "content_type", None) or "image/jpeg"
    image_data = base64.b64encode(image_bytes).decode("ascii")

    payload = {
    "model": model,
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": FOOD_SCAN_PROMPT
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{content_type};base64,{image_data}"
                    }
                }
            ]
        }
    ],
    "max_tokens": 1024,
    "temperature": 0.2,
    "stream": False,
}
    request_payloads = [payload, {key: value for key, value in payload.items() if key != "response_format"}]
    raw = None
    for attempt, request_payload in enumerate(request_payloads):
        api_request = request.Request(
            endpoint,
            data=json.dumps(request_payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with request.urlopen(api_request, timeout=45) as response:
                raw = response.read().decode("utf-8")
            break
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            if attempt == 0 and exc.code == 400 and "response_format" in detail.lower():
                continue
            if exc.code in {401, 403}:
                return {}, "مفتاح NVIDIA مرفوض أو لا يملك صلاحية استخدام الخدمة. أنشئ مفتاح API جديداً من NVIDIA ثم حدّث NVIDIA_API_KEY في .env.local وأعد تشغيل الخادم."
            return {}, f"فشل تحليل الصورة من NVIDIA: {exc.code} {detail[:180]}"
        except error.URLError as exc:
            return {}, f"تعذر الاتصال بخدمة التحليل: {exc.reason}"
        except TimeoutError:
            return {}, "انتهت مهلة الاتصال بخدمة التحليل."

    try:
        response_data = json.loads(raw)
        content = response_data["choices"][0]["message"]["content"]
        return normalize_food_scan_result(_extract_json_object(content)), ""
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return {}, f"تعذر قراءة نتيجة التحليل: {exc}"


# ---------------------------------------------------------------------------
# Streak (الأيام المتتالية مع نشاط مسجّل)
# ---------------------------------------------------------------------------

def _has_activity_on(user, date):
    """هل سجّل المستخدم أي نشاط (تمرين/وجبة/ماء/نوم) في هذا اليوم؟"""
    return (
        WorkoutLog.objects.filter(user=user, date=date).exists()
        or Meal.objects.filter(user=user, date=date).exists()
        or WaterLog.objects.filter(user=user, date=date).exists()
        or SleepLog.objects.filter(user=user, date=date).exists()
    )


def update_streak(profile, today=None):
    """تحديث الـ streak من السجلات الفعلية لآخر أيام نشاط متتالية."""
    if today is None:
        today = timezone.localdate()

    yesterday = today - timedelta(days=1)
    if _has_activity_on(profile.user, today):
        end_date = today
    elif _has_activity_on(profile.user, yesterday):
        end_date = yesterday
    else:
        profile.current_streak = 0
        profile.save(update_fields=["current_streak"])
        return profile

    streak = 0
    day = end_date
    while _has_activity_on(profile.user, day):
        streak += 1
        day -= timedelta(days=1)

    profile.current_streak = streak
    profile.last_activity_date = end_date
    if profile.current_streak > profile.longest_streak:
        profile.longest_streak = profile.current_streak

    profile.save(update_fields=["current_streak", "longest_streak", "last_activity_date"])
    return profile


# ---------------------------------------------------------------------------
# إنجازات تلقائية: تُفحص بعد كل تسجيل جديد وتُمنح مرة واحدة فقط
# ---------------------------------------------------------------------------

def _unlock(profile, slug, xp=None):
    """فتح إنجاز إن لم يُفتح من قبل. يعيد True إذا فُتح الآن."""
    achievement = Achievement.objects.filter(name=slug).first()
    if not achievement:
        return False
    _, created = UserAchievement.objects.get_or_create(
        user=profile.user, achievement=achievement
    )
    if created:
        profile.add_xp(xp if xp is not None else achievement.xp)
    return created


def check_achievements(user):
    """فحص شروط الإنجازات الشائعة بعد كل إضافة للسجلات."""
    from .models import Profile
    profile, _ = Profile.objects.get_or_create(user=user)

    workout_count = WorkoutLog.objects.filter(user=user).count()
    meal_count = Meal.objects.filter(user=user).count()
    max_weight = (
        WorkoutLog.objects.filter(user=user).order_by("-weight_kg")
        .values_list("weight_kg", flat=True).first()
    )

    unlocked = []

    if workout_count >= 1:
        if _unlock(profile, "أول تمرين"):
            unlocked.append("أول تمرين")

    if max_weight and float(max_weight) >= 100:
        if _unlock(profile, "أول 100 كغ"):
            unlocked.append("أول 100 كغ")

    if meal_count >= 100:
        if _unlock(profile, "أول 100 وجبة"):
            unlocked.append("أول 100 وجبة")

    if profile.current_streak >= 30:
        if _unlock(profile, "أول شهر متواصل"):
            unlocked.append("أول شهر متواصل")

    return unlocked


# ---------------------------------------------------------------------------
# ملخص اليوم (يُستخدم في Dashboard و Calendar)
# ---------------------------------------------------------------------------

def day_summary(user, date=None):
    """تجميع كل سجلات يوم معيّن: سعرات/بروتين/ماء/نوم/تمارين."""
    if date is None:
        date = timezone.localdate()

    meals = Meal.objects.filter(user=user, date=date)
    meals_agg = meals.aggregate(
        calories=Sum("calories"), protein=Sum("protein"),
        carbs=Sum("carbs"), fat=Sum("fat"),
    )
    water_ml = (
        WaterLog.objects.filter(user=user, date=date)
        .aggregate(total=Sum("amount_ml"))["total"] or 0
    )
    sleep = SleepLog.objects.filter(user=user, date=date).first()
    workouts = WorkoutLog.objects.filter(user=user, date=date)

    return {
        "date": date,
        "calories": meals_agg["calories"] or 0,
        "protein": meals_agg["protein"] or 0,
        "carbs": meals_agg["carbs"] or 0,
        "fat": meals_agg["fat"] or 0,
        "water_ml": water_ml,
        "water_l": round(water_ml / 1000, 2),
        "sleep_hours": sleep.hours if sleep else None,
        "sleep_quality": sleep.quality if sleep else None,
        "workouts": list(workouts),
        "workout_count": workouts.count(),
        "meals": list(meals),
    }
