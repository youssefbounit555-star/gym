import json
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from .coaching import adaptive_program_day
from .models import (
    AIConversation,
    AIRequestLog,
    DailyReadiness,
    Exercise,
    MachineProgress,
    PersonalRecord,
    SessionSet,
    TrainingProgram,
    WorkoutLog,
    WorkoutSession,
)


class AdaptiveCoachingTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="adaptive", password="pass12345")
        self.exercise = Exercise.objects.create(
            name="Test Bench Press",
            name_ar="ضغط صدر تجريبي",
            target_muscles="الصدر",
            target_muscles_en="Chest",
            equipment="Barbell",
            instructions="Press with control.",
        )
        self.program = TrainingProgram.objects.create(
            name="Adaptive test plan",
            goal="Build strength",
            level="beginner",
            location="gym",
            days_per_week=1,
            description="Test plan",
            weekly_schedule=[
                {
                    "day": 1,
                    "title_ar": "حصة الاختبار",
                    "title_en": "Test session",
                    "title_fr": "Seance test",
                    "focus_ar": "الصدر",
                    "focus_en": "Chest",
                    "focus_fr": "Pectoraux",
                    "exercises": [[self.exercise.name, 5, "8-10", 90]],
                }
            ],
        )
        profile = self.user.profile
        profile.active_program = self.program
        profile.save(update_fields=["active_program"])

    def test_readiness_calculates_score_and_is_unique_per_day(self):
        readiness = DailyReadiness.objects.create(
            user=self.user,
            sleep_hours=8,
            sleep_quality=5,
            fatigue=1,
            soreness=1,
            mood=5,
        )
        self.assertEqual(readiness.score, 100)
        self.assertEqual(readiness.intensity, "full")

        with self.assertRaises(IntegrityError), transaction.atomic():
            DailyReadiness.objects.create(user=self.user, date=readiness.date)

    def test_readiness_post_updates_the_existing_daily_check(self):
        self.client.force_login(self.user)
        today = timezone.localdate()
        DailyReadiness.objects.create(user=self.user, date=today, fatigue=5, soreness=5, mood=1)

        response = self.client.post(
            "/readiness/",
            {
                "sleep_hours": "8",
                "sleep_quality": "5",
                "fatigue": "1",
                "soreness": "1",
                "mood": "5",
                "pain_areas": "",
            },
        )

        self.assertRedirects(response, "/dashboard/")
        self.assertEqual(DailyReadiness.objects.filter(user=self.user, date=today).count(), 1)
        self.assertEqual(DailyReadiness.objects.get(user=self.user, date=today).score, 100)

    def test_pain_filters_affected_exercise(self):
        DailyReadiness.objects.create(
            user=self.user,
            sleep_hours=8,
            sleep_quality=5,
            fatigue=1,
            soreness=1,
            mood=5,
            pain_areas="ألم في الكتف الأيمن",
        )

        plan = adaptive_program_day(self.user, requested_day=1)

        self.assertEqual(plan["exercises"], [])
        self.assertTrue(any("الألم" in warning for warning in plan["warnings"]))

    def test_declining_volume_triggers_deload(self):
        now = timezone.now()
        for days_ago, volume in zip((3, 2, 1), (1000, 800, 600)):
            WorkoutSession.objects.create(
                user=self.user,
                title="Completed session",
                status="completed",
                total_volume=volume,
                completed_at=now - timedelta(days=days_ago),
            )

        plan = adaptive_program_day(self.user, requested_day=1)

        self.assertTrue(plan["deload"])
        self.assertEqual(plan["modifier"], Decimal("0.60"))
        self.assertEqual(plan["exercises"][0]["sets"], 3)


class LiveWorkoutFlowTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="live-owner", password="pass12345")
        self.other = User.objects.create_user(username="live-other", password="pass12345")
        self.exercise = Exercise.objects.create(
            name="Live Row",
            name_ar="سحب مباشر",
            target_muscles="الظهر",
            target_muscles_en="Back",
            equipment="Cable",
            instructions="Keep the spine neutral.",
        )
        self.program = TrainingProgram.objects.create(
            name="Live plan",
            goal="Strength",
            level="beginner",
            location="gym",
            days_per_week=1,
            description="Live flow test",
            weekly_schedule=[
                {
                    "day": 1,
                    "title_ar": "حصة مباشرة",
                    "title_en": "Live session",
                    "title_fr": "Seance en direct",
                    "focus_ar": "الظهر",
                    "focus_en": "Back",
                    "focus_fr": "Dos",
                    "exercises": [[self.exercise.name, 3, "8-10", 75]],
                }
            ],
        )
        profile = self.user.profile
        profile.active_program = self.program
        profile.save(update_fields=["active_program"])
        self.client.force_login(self.user)

    def start_session(self):
        response = self.client.post("/live/start/", {"day": "1"})
        session = WorkoutSession.objects.get(user=self.user, status="active")
        self.assertRedirects(response, f"/live/{session.pk}/")
        return session

    def test_start_reuses_an_active_session(self):
        session = self.start_session()
        response = self.client.post("/live/start/", {"day": "1"})

        self.assertRedirects(response, f"/live/{session.pk}/")
        self.assertEqual(WorkoutSession.objects.filter(user=self.user, status="active").count(), 1)

    def test_set_logging_is_owner_scoped_and_finish_updates_progress(self):
        session = self.start_session()
        session_exercise = session.session_exercises.get()
        payload = {
            "session_exercise_id": session_exercise.pk,
            "set_number": 1,
            "weight_kg": "60",
            "reps": 10,
            "rpe": "8",
        }
        response = self.client.post(
            f"/live/{session.pk}/set/",
            data=json.dumps(payload),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["session_volume"], 600.0)
        self.assertTrue(response.json()["projected_pr"])
        self.assertEqual(SessionSet.objects.get().volume, Decimal("600.0"))

        other_client = self.client_class()
        other_client.force_login(self.other)
        denied = other_client.post(
            f"/live/{session.pk}/set/",
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(denied.status_code, 404)

        finish = self.client.post(f"/live/{session.pk}/finish/")
        self.assertRedirects(finish, "/dashboard/")
        session.refresh_from_db()
        self.assertEqual(session.status, "completed")
        self.assertEqual(session.total_volume, Decimal("600.0"))
        self.assertTrue(WorkoutLog.objects.filter(user=self.user, exercise=self.exercise, weight_kg=60).exists())
        self.assertTrue(PersonalRecord.objects.filter(user=self.user, exercise=self.exercise, weight_kg=60).exists())
        progress = MachineProgress.objects.get(user=self.user, exercise=self.exercise)
        self.assertEqual(progress.best_weight, Decimal("60.0"))

    def test_invalid_live_values_are_rejected(self):
        session = self.start_session()
        session_exercise = session.session_exercises.get()
        response = self.client.post(
            f"/live/{session.pk}/set/",
            data=json.dumps(
                {
                    "session_exercise_id": session_exercise.pk,
                    "set_number": 1,
                    "weight_kg": "60",
                    "reps": 10,
                    "rpe": "11",
                }
            ),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(SessionSet.objects.exists())


class DataCoachTest(TestCase):
    def test_coach_uses_user_context_and_logs_the_request(self):
        user = User.objects.create_user(username="coach-user", password="pass12345")
        self.client.force_login(user)

        response = self.client.post("/coach/", {"prompt": "ماذا آكل لإكمال البروتين اليوم؟"})

        self.assertRedirects(response, "/coach/")
        conversation = AIConversation.objects.get(user=user)
        self.assertIn("protein_target", conversation.context_snapshot)
        self.assertIn("بروتين", conversation.response)
        log = AIRequestLog.objects.get(user=user, request_type="coach")
        self.assertEqual(log.status, "success")
        self.assertEqual(log.provider, "fitforge-data-coach")


class PWAEndpointTest(TestCase):
    def test_manifest_and_service_worker_are_available(self):
        manifest = self.client.get("/manifest.webmanifest")
        worker = self.client.get("/service-worker.js")

        self.assertEqual(manifest.status_code, 200)
        self.assertEqual(manifest["Content-Type"], "application/manifest+json")
        self.assertEqual(manifest.json()["display"], "standalone")
        self.assertEqual(worker.status_code, 200)
        self.assertIn("self.addEventListener", worker.content.decode())
