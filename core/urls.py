from django.contrib.auth import views as auth_views
from django.urls import include, path

from . import live_views, pwa_views, views


urlpatterns = [
    # Auth
    path("", views.home, name="home"),
    path("manifest.webmanifest", pwa_views.manifest, name="manifest"),
    path("service-worker.js", pwa_views.service_worker, name="service_worker"),
    path("signup/", views.signup, name="signup"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("password-reset/", auth_views.PasswordResetView.as_view(template_name="registration/password_reset.html"), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(template_name="registration/password_reset_done.html"), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(template_name="registration/password_reset_confirm.html"), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(template_name="registration/password_reset_complete.html"), name="password_reset_complete"),

    # Core pages
    path("dashboard/", views.dashboard, name="dashboard"),
    path("readiness/", views.readiness_check, name="readiness_check"),
    path("coach/", views.coach, name="coach"),
    path("profile/", views.profile, name="profile"),
    path("nutrition/", views.nutrition, name="nutrition"),
    path("nutrition/<int:pk>/delete/", views.delete_meal, name="delete_meal"),
    path("workouts/", views.workouts, name="workouts"),
    path("programs/", views.programs, name="programs"),
    path("programs/personal/save/", views.save_personal_plan, name="save_personal_plan"),
    path("programs/personal/event/", views.update_plan_event, name="update_plan_event"),
    path("workout-log/", views.workout_log, name="workout_log"),
    path("progress/", views.progress, name="progress"),
    path("body-scan/", views.body_scan, name="body_scan"),
    path("records/", views.personal_records, name="personal_records"),
    path("health/", views.health, name="health"),
    path("calendar/", views.calendar_view, name="calendar"),
    path("achievements/", views.achievements_view, name="achievements"),
    path("food-scanner/", views.food_scanner, name="food_scanner"),
    path("water/", views.water, name="water"),
    path("sleep/", views.sleep, name="sleep"),
    path("goals/", views.goals, name="goals"),
    path("goals/<int:pk>/update/", views.goal_update_progress, name="goal_update"),
    path("community/", views.community, name="community"),

    # Live workout
    path("live/start/", live_views.start_live_workout, name="start_live_workout"),
    path("live/<int:session_id>/", live_views.live_workout, name="live_workout"),
    path("live/<int:session_id>/set/", live_views.log_live_set, name="log_live_set"),
    path("live/<int:session_id>/exercise/<int:exercise_id>/swap/", live_views.swap_live_exercise, name="swap_live_exercise"),
    path("live/<int:session_id>/finish/", live_views.finish_live_workout, name="finish_live_workout"),

    # Product management
    path("management/", include("core.management_urls")),

    # AJAX endpoints
    path("api/food/<int:food_id>/", views.food_detail_api, name="food_detail_api"),
    path("community/<int:post_id>/like/", views.toggle_like, name="toggle_like"),

    # Static feature pages
    path("features/<slug:slug>/", views.feature_page, name="feature"),
]
