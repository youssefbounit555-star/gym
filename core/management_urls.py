from django.urls import path

from . import management_views as views


app_name = "management"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("users/", views.users, name="users"),
    path("users/<int:user_id>/action/", views.user_action, name="user_action"),
    path("exercises/", views.exercises, name="exercises"),
    path("exercises/<int:exercise_id>/status/", views.exercise_status, name="exercise_status"),
    path("programs/", views.programs, name="programs"),
    path("foods/", views.foods, name="foods"),
    path("community/", views.community, name="community"),
    path("community/<int:post_id>/moderate/", views.moderate_post, name="moderate_post"),
    path("ai/", views.ai_center, name="ai"),
    path("audit/", views.audit_logs, name="audit"),
]
