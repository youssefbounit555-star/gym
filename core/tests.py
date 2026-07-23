"""اختبارات أساسية لتطبيق FitForge.

تشمل:
- حسابات صحية (BMI, BMR, TDEE, Macros)
- نظام Streak
- إنجازات تلقائية
- واجهات (views) أساسية
"""
from datetime import timedelta
from decimal import Decimal
import base64
import json

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.utils import timezone

from .forms import (
    BodyMeasurementForm,
    FoodScanImageForm,
    FoodScanResultForm,
    ProfileForm,
    SleepLogForm,
    WaterLogForm,
)
from .models import (
    Achievement,
    CommunityPost,
    Exercise,
    Food,
    FoodScan,
    Meal,
    MealItem,
    NotificationPreference,
    Profile,
    Subscription,
    TrainingProgram,
    UserAchievement,
    WaterLog,
    WorkoutLog,
    WorkoutPlanEvent,
)
from .services import (
    _extract_json_object,
    bmi_category,
    calculate_bmi,
    calculate_bmr,
    calculate_macros,
    calculate_tdee,
    check_achievements,
    day_summary,
    health_summary,
    suggested_weight_for_log,
    update_streak,
)


# ---------------------------------------------------------------------------
# Services tests
# ---------------------------------------------------------------------------

class HealthCalculatorsTest(TestCase):
    """اختبار الحسابات الصحية."""

    def setUp(self):
        self.user = User.objects.create_user(username="test", password="pass123")
        self.profile = self.user.profile
        self.profile.full_name = "Test User"
        self.profile.age = 25
        self.profile.gender = "male"
        self.profile.height_cm = 175
        self.profile.weight_kg = 80
        self.profile.daily_activity = "متوسط"
        self.profile.goal = "خسارة الدهون وبناء العضلات"
        self.profile.save()

    def test_bmi(self):
        bmi = calculate_bmi(80, 175)
        self.assertAlmostEqual(bmi, 26.1, places=1)


    def test_bmi_category(self):
        self.assertEqual(bmi_category(17.5), "نحافة")
        self.assertEqual(bmi_category(22), "وزن طبيعي")
        self.assertEqual(bmi_category(27), "زيادة وزن")
        self.assertEqual(bmi_category(32), "سمنة")

    def test_bmr_male(self):
        # BMR = 10×80 + 6.25×175 − 5×25 + 5 = 800 + 1093.75 − 125 + 5 = 1773.75
        bmr = calculate_bmr(self.profile)
        self.assertAlmostEqual(bmr, 1774, delta=5)

    def test_tdee(self):
        tdee = calculate_tdee(self.profile)
        self.assertGreater(tdee, 0)
        # TDEE = BMR × activity_factor (متوسط = 1.55)
        bmr = calculate_bmr(self.profile)
        self.assertAlmostEqual(tdee, bmr * 1.55, delta=5)

    def test_macros_loss_goal(self):
        tdee = calculate_tdee(self.profile)
        macros = calculate_macros(tdee, "خسارة الدهون")
        self.assertEqual(macros["calories"], round(tdee * 0.85))
        self.assertGreater(macros["protein"], 0)
        self.assertGreater(macros["carbs"], 0)
        self.assertGreater(macros["fat"], 0)

    def test_health_summary(self):
        health = health_summary(self.profile)
        self.assertIn("bmi", health)
        self.assertIn("bmr", health)
        self.assertIn("tdee", health)
        self.assertIn("macros", health)
        self.assertIn("water_target_ml", health)
        self.assertAlmostEqual(health["bmi"], 26.1, places=0)

    def test_health_summary_female(self):
        self.profile.gender = "female"
        self.profile.save()
        health = health_summary(self.profile)
        # BMR أنثى أقل من ذكر
        self.assertLess(health["bmr"], 1700)


class FoodScanResponseParsingTest(TestCase):
    def test_extracts_json_from_markdown_and_surrounding_text(self):
        content = 'النتيجة:\n```json\n{"detected_foods":"Rice", "calories":200}\n```'

        self.assertEqual(_extract_json_object(content)["detected_foods"], "Rice")

    def test_extracts_json_from_structured_content(self):
        content = [{"type": "text", "text": '{"detected_foods":"Eggs", "calories":140}'}]

        self.assertEqual(_extract_json_object(content)["calories"], 140)


class StreakTest(TestCase):
    """اختبار نظام الأيام المتتالية."""

    def setUp(self):
        self.user = User.objects.create_user(username="streak", password="pass123")
        self.profile = self.user.profile
        self.today = timezone.localdate()

    def test_no_streak_initially(self):
        self.assertEqual(self.profile.current_streak, 0)

    def test_streak_starts_at_one(self):
        WorkoutLog.objects.create(user=self.user, date=self.today, weight_kg=50)
        update_streak(self.profile)
        self.assertEqual(self.profile.current_streak, 1)

    def test_streak_increases_on_consecutive_days(self):
        yesterday = self.today - timedelta(days=1)
        WorkoutLog.objects.create(user=self.user, date=yesterday, weight_kg=50)
        update_streak(self.profile)
        WorkoutLog.objects.create(user=self.user, date=self.today, weight_kg=55)
        update_streak(self.profile)
        self.assertEqual(self.profile.current_streak, 2)

    def test_streak_resets_after_gap(self):
        two_days_ago = self.today - timedelta(days=2)
        WorkoutLog.objects.create(user=self.user, date=two_days_ago, weight_kg=50)
        update_streak(self.profile)
        # يوم فارغ + نشاط اليوم → streak يبدأ من 1
        WorkoutLog.objects.create(user=self.user, date=self.today, weight_kg=55)
        update_streak(self.profile)
        self.assertEqual(self.profile.current_streak, 1)

    def test_longest_streak_updates(self):
        WorkoutLog.objects.create(user=self.user, date=self.today, weight_kg=50)
        update_streak(self.profile)
        self.assertEqual(self.profile.longest_streak, 1)


class AchievementTest(TestCase):
    """اختبار فتح الإنجازات التلقائية."""

    def setUp(self):
        self.user = User.objects.create_user(username="ach", password="pass123")
        self.profile = self.user.profile
        self.profile.xp = 0
        self.profile.level = 1
        self.profile.save(update_fields=["xp", "level"])
        Achievement.objects.create(name="أول تمرين", description="أكملت أول حصة.", xp=100, badge="Starter")
        Achievement.objects.create(name="أول 100 كغ", description="وصلت إلى 100 كغ.", xp=250, badge="Strong")

    def test_first_workout_achievement(self):
        WorkoutLog.objects.create(user=self.user, weight_kg=60)
        unlocked = check_achievements(self.user)
        self.assertIn("أول تمرين", unlocked)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.level, 2)
        self.assertEqual(self.profile.xp, 0)

    def test_100kg_achievement(self):
        WorkoutLog.objects.create(user=self.user, weight_kg=100)
        unlocked = check_achievements(self.user)
        self.assertIn("أول 100 كغ", unlocked)
        self.profile.refresh_from_db()
        self.assertGreaterEqual(self.profile.xp, 250)

    def test_no_double_unlock(self):
        WorkoutLog.objects.create(user=self.user, weight_kg=60)
        check_achievements(self.user)
        # إنجاز ثاني بدون نشاط جديد
        unlocked = check_achievements(self.user)
        self.assertNotIn("أول تمرين", unlocked)


class DaySummaryTest(TestCase):
    """اختبار ملخص اليوم."""

    def setUp(self):
        self.user = User.objects.create_user(username="day", password="pass123")

    def test_empty_day(self):
        today = timezone.localdate()
        summary = day_summary(self.user, today)
        self.assertEqual(summary["calories"], 0)
        self.assertEqual(summary["water_ml"], 0)
        self.assertIsNone(summary["sleep_hours"])
        self.assertEqual(summary["workout_count"], 0)

    def test_day_with_meals(self):
        today = timezone.localdate()
        Meal.objects.create(user=self.user, date=today, name="وجبة", calories=500, protein=30, carbs=50, fat=10)
        summary = day_summary(self.user, today)
        self.assertEqual(summary["calories"], 500)
        self.assertEqual(float(summary["protein"]), 30)
        self.assertEqual(len(summary["meals"]), 1)


# ---------------------------------------------------------------------------
# View tests (basic)
# ---------------------------------------------------------------------------

class ViewSmokeTest(TestCase):
    """اختبار أن الصفحات تُحمّل بدون خطأ."""

    def setUp(self):
        self.user = User.objects.create_user(username="viewuser", password="pass123")
        profile = self.user.profile
        profile.full_name = "View User"
        profile.age = 25
        profile.height_cm = 175
        profile.weight_kg = 80
        profile.save()

    def test_home_redirects_when_logged_in(self):
        self.client.force_login(self.user)
        response = self.client.get("/")
        self.assertRedirects(response, "/dashboard/")

    def test_dashboard_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, 200)

    def test_profile_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/profile/")
        self.assertEqual(response.status_code, 200)

    def test_nutrition_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/nutrition/")
        self.assertEqual(response.status_code, 200)

    def test_food_scanner_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/food-scanner/")
        self.assertEqual(response.status_code, 200)

    def test_old_food_scanner_feature_url_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/features/food-scanner/")
        self.assertEqual(response.status_code, 200)

    def test_health_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)

    def test_workouts_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/workouts/")
        self.assertEqual(response.status_code, 200)

    def test_community_requires_login(self):
        response = self.client.get("/community/")
        self.assertNotEqual(response.status_code, 200)

    def test_home_anonymous(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_google_login_is_available_from_auth_pages(self):
        google_login_url = "/accounts/google/login/"
        for path in ("/login/", "/signup/"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, f'href="{google_login_url}"')

    def test_calendar_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/calendar/")
        self.assertEqual(response.status_code, 200)

    def test_achievements_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/achievements/")
        self.assertEqual(response.status_code, 200)

    def test_personal_records_loads(self):
        self.client.force_login(self.user)
        response = self.client.get("/records/")
        self.assertEqual(response.status_code, 200)

    def test_programs_and_body_scan_load(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/programs/").status_code, 200)
        self.assertEqual(self.client.get("/body-scan/").status_code, 200)

    def test_user_can_choose_active_program(self):
        self.client.force_login(self.user)
        self.client.get("/programs/")
        program = TrainingProgram.objects.first()
        response = self.client.post("/programs/", {"program_id": program.pk})
        self.assertRedirects(response, "/programs/")
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.active_program, program)


class MutationSecurityTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="owner", password="pass12345")
        self.other = User.objects.create_user(username="other", password="pass12345")
        self.meal = Meal.objects.create(user=self.user, name="Lunch", calories=500)
        self.other_meal = Meal.objects.create(user=self.other, name="Private meal", calories=400)
        self.post = CommunityPost.objects.create(user=self.other, caption="Progress")
        self.client.force_login(self.user)

    def test_meal_delete_rejects_get(self):
        response = self.client.get(f"/nutrition/{self.meal.pk}/delete/")
        self.assertEqual(response.status_code, 405)
        self.assertTrue(Meal.objects.filter(pk=self.meal.pk).exists())

    def test_meal_delete_is_owner_scoped(self):
        response = self.client.post(f"/nutrition/{self.other_meal.pk}/delete/")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Meal.objects.filter(pk=self.other_meal.pk).exists())
        self.assertEqual(self.client.post(f"/nutrition/{self.meal.pk}/delete/").status_code, 302)
        self.assertFalse(Meal.objects.filter(pk=self.meal.pk).exists())

    def test_meal_delete_requires_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        response = csrf_client.post(f"/nutrition/{self.meal.pk}/delete/")
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Meal.objects.filter(pk=self.meal.pk).exists())

    def test_like_rejects_get_and_supports_post(self):
        self.assertEqual(self.client.get(f"/community/{self.post.pk}/like/").status_code, 405)
        response = self.client.post(
            f"/community/{self.post.pk}/like/",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["liked"])
        response = self.client.post(
            f"/community/{self.post.pk}/like/",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertFalse(response.json()["liked"])


class PersonalTrainingPlanTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="planner", password="pass12345")
        self.other = User.objects.create_user(username="other-planner", password="pass12345")
        self.exercise = Exercise.objects.create(
            name="Bench Press",
            name_ar="ضغط الصدر",
            name_fr="Developpe couche",
            target_muscles="الصدر",
            target_muscles_en="Chest",
            target_muscles_fr="Pectoraux",
            equipment="Barbell",
            instructions="اختبار",
            instructions_en="Test",
            instructions_fr="Test",
        )
        self.client.force_login(self.user)

    def plan_payload(self):
        return {
            "name": "My four-day plan",
            "days_per_week": 1,
            "reminders_enabled": True,
            "reminder_minutes": 30,
            "days": [
                {
                    "weekday": timezone.localdate().weekday(),
                    "time": "18:30",
                    "title": "Chest day",
                    "focus": "Strength",
                    "exercises": [
                        {
                            "exercise_id": self.exercise.id,
                            "sets": 4,
                            "reps": "8-10",
                            "rest_seconds": 120,
                        }
                    ],
                }
            ],
        }

    def test_user_can_create_and_activate_personal_plan(self):
        response = self.client.post(
            "/programs/personal/save/",
            {"plan_payload": json.dumps(self.plan_payload())},
        )
        self.assertRedirects(response, "/programs/")
        program = TrainingProgram.objects.get(user=self.user, is_template=False)
        self.assertEqual(program.days_per_week, 1)
        self.assertEqual(program.weekly_schedule[0]["time"], "18:30")
        self.assertEqual(program.weekly_schedule[0]["exercises"][0]["exercise_id"], self.exercise.id)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.active_program, program)

    def test_postponing_one_workout_does_not_change_recurring_plan(self):
        self.client.post(
            "/programs/personal/save/",
            {"plan_payload": json.dumps(self.plan_payload())},
        )
        program = TrainingProgram.objects.get(user=self.user, is_template=False)
        original_date = timezone.localdate()
        postponed_date = original_date + timedelta(days=1)
        response = self.client.post(
            "/programs/personal/event/",
            {
                "program_id": program.id,
                "original_date": original_date.isoformat(),
                "scheduled_date": postponed_date.isoformat(),
                "action": "postpone",
            },
        )
        self.assertRedirects(response, "/programs/")
        event = WorkoutPlanEvent.objects.get(user=self.user, program=program)
        self.assertEqual(event.scheduled_date, postponed_date)
        program.refresh_from_db()
        self.assertEqual(program.days_per_week, 1)
        self.assertEqual(program.weekly_schedule[0]["weekday"], original_date.weekday())

    def test_user_cannot_change_another_users_plan_event(self):
        other_program = TrainingProgram.objects.create(
            user=self.other,
            is_template=False,
            name="Private",
            goal="Fitness",
            description="Private plan",
        )
        response = self.client.post(
            "/programs/personal/event/",
            {
                "program_id": other_program.id,
                "original_date": timezone.localdate().isoformat(),
                "action": "completed",
            },
        )
        self.assertEqual(response.status_code, 404)


class DataValidationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="validations", password="pass12345")

    def test_profile_rejects_out_of_range_values(self):
        form = ProfileForm(
            data={
                "full_name": "Test",
                "age": 12,
                "gender": "male",
                "height_cm": 80,
                "weight_kg": 10,
                "body_fat": 90,
                "body_type": "mesomorph",
                "experience_level": "beginner",
                "goal": "fitness",
                "daily_activity": "moderate",
                "injuries": "",
                "food_allergies": "",
                "equipment_available": "gym",
            },
            instance=self.user.profile,
        )
        self.assertFalse(form.is_valid())
        self.assertTrue({"age", "height_cm", "weight_kg", "body_fat"}.issubset(form.errors))

    def test_sleep_water_and_measurement_limits(self):
        sleep = SleepLogForm(data={"date": timezone.localdate(), "hours": 25, "quality": 101})
        water = WaterLogForm(data={"date": timezone.localdate(), "amount_ml": 20})
        measurement = BodyMeasurementForm(data={"date": timezone.localdate(), "weight_kg": 20, "body_fat": 75})
        self.assertFalse(sleep.is_valid())
        self.assertFalse(water.is_valid())
        self.assertFalse(measurement.is_valid())

    def test_legacy_related_rows_exist(self):
        self.assertTrue(Profile.objects.filter(user=self.user).exists())
        self.assertTrue(Subscription.objects.filter(user=self.user).exists())
        self.assertTrue(NotificationPreference.objects.filter(user=self.user).exists())


class NutritionCompositionTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="nutrition-items", password="pass12345")
        self.food = Food.objects.create(name="Rice", calories=130, protein=Decimal("2.7"), carbs=28, fat=Decimal("0.3"))

    def test_meal_item_scales_and_recalculates_totals(self):
        meal = Meal.objects.create(user=self.user, name="Rice meal")
        item = MealItem.objects.create(meal=meal, food=self.food, quantity=150, unit="g")
        meal.recalculate_totals()
        item.refresh_from_db()
        meal.refresh_from_db()
        self.assertEqual(item.calories, Decimal("195.0"))
        self.assertEqual(item.protein, Decimal("4.1"))
        self.assertEqual(meal.calories, 195)
        self.assertEqual(meal.protein, Decimal("4.1"))

    def test_nutrition_view_creates_multi_item_meal(self):
        self.client.force_login(self.user)
        data = {
            "name": "Lunch",
            "meal_type": "lunch",
            "date": str(timezone.localdate()),
            "notes": "",
            "items-TOTAL_FORMS": "4",
            "items-INITIAL_FORMS": "0",
            "items-MIN_NUM_FORMS": "1",
            "items-MAX_NUM_FORMS": "1000",
            "items-0-food": str(self.food.pk),
            "items-0-quantity": "200",
            "items-0-unit": "g",
        }
        response = self.client.post("/nutrition/", data)
        self.assertEqual(response.status_code, 302)
        meal = Meal.objects.get(user=self.user, name="Lunch")
        self.assertEqual(meal.items.count(), 1)
        self.assertEqual(meal.calories, 260)

    def test_ai_quantity_rescales_unchanged_nutrition(self):
        scan = FoodScan.objects.create(
            user=self.user, detected_foods="Rice", calories=100, protein=10, carbs=20, fat=2, sugar=1, fiber=3, sodium_mg=50, quantity=1
        )
        form = FoodScanResultForm(
            data={
                "detected_foods": "Rice", "calories": 100, "protein": 10, "carbs": 20, "fat": 2,
                "sugar": 1, "fiber": 3, "sodium_mg": 50, "accuracy": 90, "quantity": 2,
            },
            instance=scan,
        )
        self.assertTrue(form.is_valid(), form.errors)
        updated = form.save()
        self.assertEqual(updated.calories, 200)
        self.assertEqual(updated.protein, Decimal("20.0"))
        self.assertEqual(updated.sodium_mg, 100)

    def test_food_scan_rejects_unsupported_image(self):
        gif = base64.b64decode("R0lGODdhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==")
        form = FoodScanImageForm(files={"image": SimpleUploadedFile("meal.gif", gif, content_type="image/gif")})
        self.assertFalse(form.is_valid())


class WeightSuggestionTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="weights", password="pass12345")
        self.exercise = Exercise.objects.create(
            name="Test Press", target_muscles="Chest", equipment="Barbell", instructions="Press"
        )

    def test_increases_after_two_successful_sessions(self):
        WorkoutLog.objects.create(user=self.user, exercise=self.exercise, weight_kg=50, reps=10)
        latest = WorkoutLog.objects.create(user=self.user, exercise=self.exercise, weight_kg=50, reps=12)
        self.assertEqual(suggested_weight_for_log(latest), Decimal("52.5"))

    def test_holds_or_reduces_when_reps_are_low(self):
        moderate = WorkoutLog.objects.create(user=self.user, exercise=self.exercise, weight_kg=50, reps=8)
        self.assertEqual(suggested_weight_for_log(moderate), Decimal("50.0"))
        failed = WorkoutLog.objects.create(user=self.user, exercise=self.exercise, weight_kg=50, reps=4)
        self.assertEqual(suggested_weight_for_log(failed), Decimal("47.5"))
