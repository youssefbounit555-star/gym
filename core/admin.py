from django.contrib import admin

from .models import (
    AIRequestLog,
    AIConversation,
    AdminAuditLog,
    Achievement,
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
    NotificationPreference,
    PersonalRecord,
    Profile,
    SleepLog,
    SessionExercise,
    SessionSet,
    Subscription,
    TrainingProgram,
    UserAchievement,
    WaterLog,
    WorkoutLog,
    WorkoutSession,
)


# ---------- Inline ----------

class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ("user", "text", "created_at")


class LikeInline(admin.TabularInline):
    model = Like
    extra = 0
    readonly_fields = ("user", "created_at")


class MealItemInline(admin.TabularInline):
    model = MealItem
    extra = 0


class SessionExerciseInline(admin.TabularInline):
    model = SessionExercise
    extra = 0
    readonly_fields = ("exercise", "order", "target_sets", "target_reps", "rest_seconds", "suggested_weight", "completed")


# ---------- ModelAdmin ----------

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "age", "gender", "weight_kg", "experience_level", "current_streak", "xp", "level")
    list_filter = ("gender", "body_type", "experience_level")
    search_fields = ("user__username", "full_name")
    list_editable = ("xp", "level", "current_streak")
    readonly_fields = ("longest_streak", "last_activity_date")


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ("name", "calories", "protein", "carbs", "fat", "fiber")
    list_filter = ("calories",)
    search_fields = ("name",)


@admin.register(Meal)
class MealAdmin(admin.ModelAdmin):
    list_display = ("user", "name", "meal_type", "date", "calories", "protein")
    list_filter = ("meal_type", "date")
    search_fields = ("name", "user__username")
    date_hierarchy = "date"
    inlines = [MealItemInline]


@admin.register(MealItem)
class MealItemAdmin(admin.ModelAdmin):
    list_display = ("meal", "food", "quantity", "unit", "calories")
    list_filter = ("unit",)
    search_fields = ("name", "food__name", "meal__name")


@admin.register(FoodScan)
class FoodScanAdmin(admin.ModelAdmin):
    list_display = ("user", "detected_foods", "calories", "accuracy", "created_at")
    list_filter = ("created_at",)
    readonly_fields = ("created_at",)


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("name", "target_muscles", "equipment", "difficulty")
    list_filter = ("equipment", "difficulty", "target_muscles")
    search_fields = ("name", "target_muscles")


@admin.register(TrainingProgram)
class TrainingProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "goal", "level", "location", "days_per_week", "is_template")
    list_filter = ("level", "location", "is_template")
    search_fields = ("name",)
    filter_horizontal = ("exercises",)


@admin.register(WorkoutLog)
class WorkoutLogAdmin(admin.ModelAdmin):
    list_display = ("user", "exercise_name", "date", "sets", "reps", "weight_kg")
    list_filter = ("date",)
    search_fields = ("user__username", "exercise_name")
    date_hierarchy = "date"


@admin.register(DailyReadiness)
class DailyReadinessAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "score", "intensity", "sleep_hours", "fatigue", "pain_areas")
    list_filter = ("intensity", "date")
    readonly_fields = ("score", "recommendation", "created_at", "updated_at")


@admin.register(WorkoutSession)
class WorkoutSessionAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "status", "intensity_modifier", "total_volume", "started_at", "completed_at")
    list_filter = ("status", "started_at")
    readonly_fields = ("started_at", "completed_at", "total_volume")
    inlines = [SessionExerciseInline]


@admin.register(SessionExercise)
class SessionExerciseAdmin(admin.ModelAdmin):
    list_display = ("session", "order", "exercise", "target_sets", "target_reps", "suggested_weight", "completed")
    list_filter = ("completed",)


@admin.register(SessionSet)
class SessionSetAdmin(admin.ModelAdmin):
    list_display = ("session_exercise", "set_number", "weight_kg", "reps", "rpe", "completed_at")
    readonly_fields = ("completed_at",)


@admin.register(MachineProgress)
class MachineProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "machine_name", "last_weight", "best_weight", "suggested_next_weight", "last_used_at")
    list_filter = ("last_used_at",)
    search_fields = ("user__username", "machine_name")


@admin.register(PersonalRecord)
class PersonalRecordAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "value", "record_type", "achieved_at")
    list_filter = ("record_type", "achieved_at")
    search_fields = ("title", "user__username")


@admin.register(BodyMeasurement)
class BodyMeasurementAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "weight_kg", "body_fat", "waist_cm")
    list_filter = ("date",)
    date_hierarchy = "date"


@admin.register(BodyScan)
class BodyScanAdmin(admin.ModelAdmin):
    list_display = ("user", "body_fat_estimate", "symmetry_score", "created_at")
    readonly_fields = ("created_at",)


@admin.register(WaterLog)
class WaterLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "amount_ml")
    list_filter = ("date",)
    date_hierarchy = "date"


@admin.register(SleepLog)
class SleepLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "hours", "quality", "bedtime", "wake_time")
    list_filter = ("date",)
    date_hierarchy = "date"


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ("user", "goal_type", "target_value", "current_value", "deadline")
    list_filter = ("goal_type",)


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "xp", "badge")
    search_fields = ("name",)


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ("user", "achievement", "unlocked_at")
    list_filter = ("achievement",)


@admin.register(CommunityPost)
class CommunityPostAdmin(admin.ModelAdmin):
    list_display = ("user", "caption_preview", "created_at")
    list_filter = ("created_at",)
    search_fields = ("caption", "user__username")
    inlines = [CommentInline, LikeInline]
    date_hierarchy = "created_at"

    @admin.display(description="Caption")
    def caption_preview(self, obj):
        text = obj.caption or ""
        return text[:50] + "…" if len(text) > 50 else text


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "text", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "user__username")


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "created_at")
    list_filter = ("created_at",)


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "is_active", "started_at", "expires_at")
    list_filter = ("plan", "is_active")
    list_editable = ("plan", "is_active")


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "meal_time", "workout_time", "drink_water", "sleep_time", "weigh_in")


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ("user", "prompt_preview", "created_at")
    readonly_fields = ("created_at",)
    search_fields = ("prompt",)

    @admin.display(description="Prompt")
    def prompt_preview(self, obj):
        text = obj.prompt or ""
        return text[:50] + "…" if len(text) > 50 else text


@admin.register(AIRequestLog)
class AIRequestLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "request_type", "provider", "model_name", "status", "duration_ms", "estimated_cost")
    list_filter = ("status", "request_type", "provider")
    readonly_fields = ("created_at",)


@admin.register(AdminAuditLog)
class AdminAuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "target_type", "target_label", "reason", "ip_address")
    list_filter = ("action", "target_type", "created_at")
    search_fields = ("actor__username", "action", "target_label", "reason")
    readonly_fields = ("actor", "action", "target_type", "target_id", "target_label", "reason", "metadata", "ip_address", "created_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
