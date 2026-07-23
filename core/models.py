from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

class Profile(models.Model):
    BODY_TYPES = [
        ("ectomorph", "Ectomorph"),
        ("mesomorph", "Mesomorph"),
        ("endomorph", "Endomorph"),
    ]
    EXPERIENCE_LEVELS = [
        ("beginner", "مبتدئ"),
        ("intermediate", "متوسط"),
        ("advanced", "محترف"),
    ]
    GENDERS = [("male", "ذكر"), ("female", "أنثى"), ("other", "آخر")]
    EQUIPMENT = [("gym", "Gym"), ("home", "Home"), ("both", "Gym + Home")]
    DAILY_ACTIVITIES = [
        ("sedentary", "خامل"),
        ("light", "خفيف"),
        ("moderate", "متوسط"),
        ("active", "نشط"),
        ("very_active", "عالي جداً"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=120, blank=True)
    age = models.PositiveIntegerField(default=18, validators=[MinValueValidator(13), MaxValueValidator(100)])
    gender = models.CharField(max_length=20, choices=GENDERS, blank=True)
    height_cm = models.PositiveIntegerField(default=175, validators=[MinValueValidator(100), MaxValueValidator(250)])
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1, default=75, validators=[MinValueValidator(25), MaxValueValidator(350)])
    body_fat = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(2), MaxValueValidator(70)])
    body_type = models.CharField(max_length=20, choices=BODY_TYPES, default="mesomorph")
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_LEVELS, default="beginner")
    goal = models.CharField(max_length=160, default="خسارة الدهون وبناء العضلات")
    daily_activity = models.CharField(max_length=20, choices=DAILY_ACTIVITIES, default="moderate")
    injuries = models.TextField(blank=True)
    food_allergies = models.TextField(blank=True)
    equipment_available = models.CharField(max_length=20, choices=EQUIPMENT, default="gym")
    active_program = models.ForeignKey(
        "TrainingProgram",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="active_profiles",
    )
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    # Gamification + streak
    xp = models.PositiveIntegerField(default=0)
    level = models.PositiveIntegerField(default=1)
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(age__gte=13, age__lte=100), name="profile_age_range"),
            models.CheckConstraint(condition=models.Q(height_cm__gte=100, height_cm__lte=250), name="profile_height_range"),
            models.CheckConstraint(condition=models.Q(weight_kg__gte=25, weight_kg__lte=350), name="profile_weight_range"),
            models.CheckConstraint(condition=models.Q(body_fat__isnull=True) | models.Q(body_fat__gte=2, body_fat__lte=70), name="profile_body_fat_range"),
        ]

    def __str__(self):
        return self.full_name or self.user.username

    @property
    def xp_for_next_level(self):
        """XP المطلوب للوصول للمستوى التالي (منحنى تصاعدي)."""
        return 100 * (self.level ** 2)

    def add_xp(self, amount):
        """إضافة XP مع ترقية المستوى تلقائياً عند تجاوز الحد."""
        self.xp += amount
        while self.xp >= self.xp_for_next_level:
            self.xp -= self.xp_for_next_level
            self.level += 1
        self.save(update_fields=["xp", "level"])


class Food(models.Model):
    name = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120, blank=True)
    name_fr = models.CharField(max_length=120, blank=True)
    calories = models.PositiveIntegerField(default=0)
    protein = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    sugar = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    fiber = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    sodium_mg = models.PositiveIntegerField(default=0)
    serving_size_g = models.DecimalField(max_digits=7, decimal_places=1, default=100, validators=[MinValueValidator(1), MaxValueValidator(5000)])

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]


class Meal(models.Model):
    MEAL_TYPES = [
        ("breakfast", "فطور"),
        ("lunch", "غداء"),
        ("dinner", "عشاء"),
        ("snack", "Snack"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=140)
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPES, default="breakfast")
    date = models.DateField(default=timezone.localdate)
    calories = models.PositiveIntegerField(default=0)
    protein = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.user}"

    def recalculate_totals(self):
        totals = self.items.aggregate(
            calories=models.Sum("calories"),
            protein=models.Sum("protein"),
            carbs=models.Sum("carbs"),
            fat=models.Sum("fat"),
        )
        self.calories = round(totals["calories"] or 0)
        self.protein = totals["protein"] or 0
        self.carbs = totals["carbs"] or 0
        self.fat = totals["fat"] or 0
        self.save(update_fields=["calories", "protein", "carbs", "fat"])

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["user", "date"], name="meal_user_date_idx")]


class MealItem(models.Model):
    UNITS = [
        ("g", "غرام"),
        ("ml", "مل"),
        ("piece", "قطعة"),
        ("cup", "كوب"),
        ("serving", "حصة"),
    ]
    UNIT_GRAMS = {
        "g": Decimal("1"),
        "ml": Decimal("1"),
        "piece": None,
        "cup": Decimal("240"),
        "serving": None,
    }

    meal = models.ForeignKey(Meal, on_delete=models.CASCADE, related_name="items")
    food = models.ForeignKey(Food, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=140, blank=True)
    quantity = models.DecimalField(max_digits=8, decimal_places=2, default=100, validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(10000)])
    unit = models.CharField(max_length=20, choices=UNITS, default="g")
    calories = models.DecimalField(max_digits=8, decimal_places=1, default=0)
    protein = models.DecimalField(max_digits=8, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=8, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=8, decimal_places=1, default=0)

    def nutrition_factor(self):
        if not self.food:
            return Decimal("1")
        grams_per_unit = self.UNIT_GRAMS.get(self.unit)
        if grams_per_unit is None:
            grams_per_unit = self.food.serving_size_g
        return (self.quantity * grams_per_unit) / Decimal("100")

    def save(self, *args, **kwargs):
        if self.food:
            self.name = self.food.name
            factor = self.nutrition_factor()
            precision = Decimal("0.1")
            self.calories = (Decimal(self.food.calories) * factor).quantize(precision, rounding=ROUND_HALF_UP)
            self.protein = (self.food.protein * factor).quantize(precision, rounding=ROUND_HALF_UP)
            self.carbs = (self.food.carbs * factor).quantize(precision, rounding=ROUND_HALF_UP)
            self.fat = (self.food.fat * factor).quantize(precision, rounding=ROUND_HALF_UP)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name or self.food} - {self.quantity} {self.unit}"

    class Meta:
        ordering = ["id"]


class FoodScan(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="food_scans/", blank=True, null=True)
    detected_foods = models.CharField(max_length=255, blank=True)
    calories = models.PositiveIntegerField(default=0)
    protein = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    carbs = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    fat = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    sugar = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    fiber = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    sodium_mg = models.PositiveIntegerField(default=0)
    accuracy = models.PositiveIntegerField(default=90, validators=[MaxValueValidator(100)])
    quantity = models.DecimalField(max_digits=5, decimal_places=2, default=1, validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(100)])
    created_at = models.DateTimeField(auto_now_add=True)


class Exercise(models.Model):
    STATUSES = [("draft", "مسودة"), ("published", "منشور"), ("hidden", "مخفي")]

    name = models.CharField(max_length=140)
    name_ar = models.CharField(max_length=140, blank=True)
    name_fr = models.CharField(max_length=140, blank=True)
    target_muscles = models.CharField(max_length=180)
    target_muscles_en = models.CharField(max_length=180, blank=True)
    target_muscles_fr = models.CharField(max_length=180, blank=True)
    secondary_muscles = models.CharField(max_length=180, blank=True)
    secondary_muscles_en = models.CharField(max_length=180, blank=True)
    secondary_muscles_fr = models.CharField(max_length=180, blank=True)
    equipment = models.CharField(max_length=120)
    difficulty = models.CharField(max_length=60, default="متوسط")
    instructions = models.TextField()
    instructions_en = models.TextField(blank=True)
    instructions_fr = models.TextField(blank=True)
    common_mistakes = models.TextField(blank=True)
    common_mistakes_en = models.TextField(blank=True)
    common_mistakes_fr = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="published")

    def __str__(self):
        return self.name


class TrainingProgram(models.Model):
    LEVELS = Profile.EXPERIENCE_LEVELS
    LOCATIONS = [("gym", "Gym"), ("home", "Home")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=140)
    name_en = models.CharField(max_length=140, blank=True)
    name_fr = models.CharField(max_length=140, blank=True)
    goal = models.CharField(max_length=160)
    goal_en = models.CharField(max_length=160, blank=True)
    goal_fr = models.CharField(max_length=160, blank=True)
    level = models.CharField(max_length=20, choices=LEVELS, default="beginner")
    location = models.CharField(max_length=20, choices=LOCATIONS, default="gym")
    days_per_week = models.PositiveIntegerField(default=4)
    description = models.TextField()
    description_en = models.TextField(blank=True)
    description_fr = models.TextField(blank=True)
    exercises = models.ManyToManyField(Exercise, blank=True)
    weekly_schedule = models.JSONField(default=list, blank=True)
    meal_plan = models.JSONField(default=list, blank=True)
    daily_water_ml = models.PositiveIntegerField(default=2500)
    image_url = models.URLField(blank=True)
    is_featured = models.BooleanField(default=False)
    is_template = models.BooleanField(default=True)
    reminders_enabled = models.BooleanField(default=True)
    reminder_minutes = models.PositiveIntegerField(
        default=30,
        validators=[MinValueValidator(0), MaxValueValidator(1440)],
    )

    def __str__(self):
        return self.name


class WorkoutPlanEvent(models.Model):
    """A one-week exception without changing the user's recurring plan."""

    STATUSES = [
        ("postponed", "مؤجلة"),
        ("completed", "مكتملة"),
        ("skipped", "فائتة"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="workout_plan_events",
    )
    program = models.ForeignKey(
        TrainingProgram,
        on_delete=models.CASCADE,
        related_name="schedule_events",
    )
    original_date = models.DateField()
    scheduled_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUSES, default="postponed")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["scheduled_date", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "program", "original_date"],
                name="unique_workout_plan_event",
            )
        ]
        indexes = [
            models.Index(
                fields=["user", "scheduled_date"],
                name="plan_event_user_date_idx",
            )
        ]


class WorkoutLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.SET_NULL, null=True, blank=True)
    exercise_name = models.CharField(max_length=140, blank=True)
    date = models.DateField(default=timezone.localdate)
    sets = models.PositiveIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(30)])
    reps = models.PositiveIntegerField(default=10, validators=[MinValueValidator(1), MaxValueValidator(500)])
    weight_kg = models.DecimalField(max_digits=6, decimal_places=1, default=0, validators=[MinValueValidator(0), MaxValueValidator(1000)])
    notes = models.TextField(blank=True)

    @property
    def volume(self):
        return float(self.sets) * float(self.reps) * float(self.weight_kg)

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["user", "date"], name="workout_user_date_idx")]


class DailyReadiness(models.Model):
    INTENSITIES = [
        ("full", "شدة كاملة"),
        ("moderate", "شدة متوسطة"),
        ("light", "حصة خفيفة"),
        ("recovery", "تعافٍ فقط"),
    ]
    RATING_CHOICES = [
    (1, "1 - ضعيف"),
    (2, "2"),
    (3, "3"),
    (4, "4"),
    (5, "5 - ممتاز"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="readiness_checks")
    date = models.DateField(default=timezone.localdate)
    sleep_hours = models.DecimalField(max_digits=4, decimal_places=1, default=7, validators=[MinValueValidator(0), MaxValueValidator(24)])
    sleep_quality = models.PositiveIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(5)])
    fatigue = models.PositiveIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(5)])
    soreness = models.PositiveIntegerField(default=2, validators=[MinValueValidator(1), MaxValueValidator(5)])
    mood = models.PositiveIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(5)])
    pain_areas = models.CharField(max_length=220, blank=True)
    score = models.PositiveIntegerField(default=70, validators=[MaxValueValidator(100)])
    intensity = models.CharField(max_length=20, choices=INTENSITIES, default="moderate")
    recommendation = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def calculate(self):
        sleep_score = min(float(self.sleep_hours) / 8, 1) * 30
        quality_score = (self.sleep_quality / 5) * 20
        fatigue_score = ((6 - self.fatigue) / 5) * 20
        soreness_score = ((6 - self.soreness) / 5) * 15
        mood_score = (self.mood / 5) * 15
        pain_penalty = 15 if self.pain_areas.strip() else 0
        self.score = round(max(0, min(100, sleep_score + quality_score + fatigue_score + soreness_score + mood_score - pain_penalty)))
        if self.score >= 80:
            self.intensity = "full"
            self.recommendation = "جاهز لحصة كاملة مع محاولة تقدم صغيرة ومدروسة."
        elif self.score >= 60:
            self.intensity = "moderate"
            self.recommendation = "نفّذ الحصة مع خفض مجموعة واحدة من التمارين المساعدة."
        elif self.score >= 40:
            self.intensity = "light"
            self.recommendation = "خفّض الحجم والوزن وابتعد عن التكرارات القريبة من الفشل."
        else:
            self.intensity = "recovery"
            self.recommendation = "اليوم للتعافي والمشي والحركة الخفيفة، بلا حصة مقاومة ثقيلة."
        return self.score

    def save(self, *args, **kwargs):
        self.calculate()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [models.UniqueConstraint(fields=["user", "date"], name="unique_daily_readiness")]
        indexes = [models.Index(fields=["user", "date"], name="readiness_user_date_idx")]


class WorkoutSession(models.Model):
    STATUSES = [("active", "نشطة"), ("completed", "مكتملة"), ("abandoned", "متوقفة")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workout_sessions")
    program = models.ForeignKey(TrainingProgram, on_delete=models.SET_NULL, null=True, blank=True)
    readiness = models.ForeignKey(DailyReadiness, on_delete=models.SET_NULL, null=True, blank=True)
    day_number = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=160)
    status = models.CharField(max_length=20, choices=STATUSES, default="active")
    intensity_modifier = models.DecimalField(max_digits=4, decimal_places=2, default=1)
    started_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    total_volume = models.DecimalField(max_digits=12, decimal_places=1, default=0)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]
        indexes = [models.Index(fields=["user", "status"], name="session_user_status_idx")]


class SessionExercise(models.Model):
    session = models.ForeignKey(WorkoutSession, on_delete=models.CASCADE, related_name="session_exercises")
    exercise = models.ForeignKey(Exercise, on_delete=models.PROTECT)
    alternative_exercise = models.ForeignKey(Exercise, on_delete=models.SET_NULL, null=True, blank=True, related_name="alternative_in_sessions")
    order = models.PositiveIntegerField(default=1)
    target_sets = models.PositiveIntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(20)])
    target_reps = models.CharField(max_length=30, default="8-10")
    rest_seconds = models.PositiveIntegerField(default=90, validators=[MinValueValidator(0), MaxValueValidator(900)])
    suggested_weight = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]
        constraints = [models.UniqueConstraint(fields=["session", "order"], name="unique_session_exercise_order")]


class SessionSet(models.Model):
    session_exercise = models.ForeignKey(SessionExercise, on_delete=models.CASCADE, related_name="sets")
    set_number = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(30)])
    weight_kg = models.DecimalField(max_digits=6, decimal_places=1, default=0, validators=[MinValueValidator(0), MaxValueValidator(1000)])
    reps = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(500)])
    rpe = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(10)])
    completed_at = models.DateTimeField(default=timezone.now)

    @property
    def volume(self):
        return self.weight_kg * self.reps

    class Meta:
        ordering = ["set_number"]
        constraints = [models.UniqueConstraint(fields=["session_exercise", "set_number"], name="unique_live_session_set")]


class MachineProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.SET_NULL, null=True, blank=True)
    machine_name = models.CharField(max_length=140)
    last_weight = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    best_weight = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    suggested_next_weight = models.DecimalField(max_digits=6, decimal_places=1, default=0)
    last_used_at = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ["machine_name"]
        constraints = [
            models.UniqueConstraint(fields=["user", "machine_name"], name="unique_machine_progress_name"),
            models.UniqueConstraint(fields=["user", "exercise"], condition=models.Q(exercise__isnull=False), name="unique_machine_progress_exercise"),
        ]


class PersonalRecord(models.Model):
    RECORD_TYPES = [
        ("max_weight", "أعلى وزن"),
        ("max_reps", "أكبر عدد تكرارات"),
        ("best_volume", "أكبر حجم تدريبي"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=140)
    value = models.CharField(max_length=80)
    weight_kg = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    reps = models.PositiveIntegerField(default=1)
    record_type = models.CharField(max_length=80, choices=RECORD_TYPES, default="max_weight")
    achieved_at = models.DateField(default=timezone.localdate)
    is_automatic = models.BooleanField(default=False)

    class Meta:
        ordering = ["-achieved_at", "-id"]


class BodyMeasurement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1, validators=[MinValueValidator(25), MaxValueValidator(350)])
    body_fat = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(2), MaxValueValidator(70)])
    chest_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(30), MaxValueValidator(250)])
    waist_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(30), MaxValueValidator(250)])
    arm_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(10), MaxValueValidator(100)])
    thigh_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True, validators=[MinValueValidator(20), MaxValueValidator(150)])

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["user", "date"], name="measure_user_date_idx")]


class BodyScan(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="body_scans/", blank=True, null=True)
    body_fat_estimate = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    weak_muscles = models.CharField(max_length=220, blank=True)
    strong_muscles = models.CharField(max_length=220, blank=True)
    symmetry_score = models.PositiveIntegerField(default=85)
    improvement_plan = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class WaterLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate)
    amount_ml = models.PositiveIntegerField(default=250, validators=[MinValueValidator(50), MaxValueValidator(10000)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["user", "date"], name="water_user_date_idx")]


class SleepLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate)
    hours = models.DecimalField(max_digits=4, decimal_places=1, default=7, validators=[MinValueValidator(0), MaxValueValidator(24)])
    quality = models.PositiveIntegerField(default=80, validators=[MaxValueValidator(100)])
    bedtime = models.TimeField(null=True, blank=True)
    wake_time = models.TimeField(null=True, blank=True)

    class Meta:
        ordering = ["-date", "-id"]
        indexes = [models.Index(fields=["user", "date"], name="sleep_user_date_idx")]
        constraints = [
            models.CheckConstraint(condition=models.Q(hours__gte=0, hours__lte=24), name="sleep_hours_range"),
            models.CheckConstraint(condition=models.Q(quality__gte=0, quality__lte=100), name="sleep_quality_range"),
        ]


class Goal(models.Model):
    TYPES = [
        ("weight", "هدف الوزن"),
        ("calories", "هدف السعرات"),
        ("protein", "هدف البروتين"),
        ("water", "هدف الماء"),
        ("sleep", "هدف النوم"),
        ("workouts", "هدف التمارين"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    goal_type = models.CharField(max_length=20, choices=TYPES)
    target_value = models.DecimalField(max_digits=8, decimal_places=1)
    current_value = models.DecimalField(max_digits=8, decimal_places=1, default=0)
    deadline = models.DateField(null=True, blank=True)


class Achievement(models.Model):
    name = models.CharField(max_length=120)
    description = models.TextField()
    xp = models.PositiveIntegerField(default=100)
    badge = models.CharField(max_length=80, default="Badge")

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "achievement"], name="unique_user_achievement"),
        ]


class CommunityPost(models.Model):
    STATUSES = [("published", "منشور"), ("hidden", "مخفي"), ("removed", "محذوف إداريًا")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="community/", blank=True, null=True)
    caption = models.TextField()
    status = models.CharField(max_length=20, choices=STATUSES, default="published")
    moderation_note = models.CharField(max_length=240, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Comment(models.Model):
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=240)
    created_at = models.DateTimeField(auto_now_add=True)


class Like(models.Model):
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("post", "user")


class Subscription(models.Model):
    PLANS = [("Free", "Free"), ("Pro", "Pro"), ("Coach", "Coach")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    plan = models.CharField(max_length=60, choices=PLANS, default="Free")
    is_active = models.BooleanField(default=False)
    started_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)


class NotificationPreference(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    meal_time = models.BooleanField(default=True)
    workout_time = models.BooleanField(default=True)
    drink_water = models.BooleanField(default=True)
    sleep_time = models.BooleanField(default=True)
    weigh_in = models.BooleanField(default=True)


class AIConversation(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    prompt = models.TextField()
    response = models.TextField(blank=True)
    context_snapshot = models.JSONField(default=dict, blank=True)
    provider = models.CharField(max_length=40, default="fitforge-data-coach")
    created_at = models.DateTimeField(auto_now_add=True)


class AIRequestLog(models.Model):
    STATUSES = [("success", "ناجح"), ("failed", "فاشل"), ("pending", "قيد التنفيذ")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    request_type = models.CharField(max_length=40)
    provider = models.CharField(max_length=60, blank=True)
    model_name = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="success")
    duration_ms = models.PositiveIntegerField(default=0)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    error_message = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["request_type", "created_at"], name="ai_type_created_idx")]


class AdminAuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="admin_audit_actions")
    action = models.CharField(max_length=80)
    target_type = models.CharField(max_length=80)
    target_id = models.CharField(max_length=80, blank=True)
    target_label = models.CharField(max_length=200, blank=True)
    reason = models.CharField(max_length=300)
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["actor", "created_at"], name="audit_actor_date_idx")]
