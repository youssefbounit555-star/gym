"""Context processor يضيف بيانات الـ profile وXP لكل القوالب.

يجعل شريط XP في الـ sidebar يعمل تلقائياً دون تمرير البيانات من كل view.
"""
from django.utils import timezone

from .models import Profile, WorkoutPlanEvent


def user_profile(request):
    ctx = {"profile": None, "xp_pct": 0, "plan_reminder": None}
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return ctx
    profile = Profile.objects.filter(user=user).first()
    if not profile:
        return ctx
    next_level_xp = profile.xp_for_next_level or 1
    pct = min(round((profile.xp / next_level_xp) * 100), 100) if next_level_xp > 0 else 0
    ctx["profile"] = profile
    ctx["xp_pct"] = pct
    program = profile.active_program
    if program and not program.is_template and program.reminders_enabled:
        today = timezone.localdate()
        moved_here = WorkoutPlanEvent.objects.filter(
            user=user,
            program=program,
            scheduled_date=today,
            status="postponed",
        ).first()
        changed_today = WorkoutPlanEvent.objects.filter(
            user=user,
            program=program,
            original_date=today,
        ).first()
        if moved_here:
            target_weekday = moved_here.original_date.weekday()
        elif changed_today:
            target_weekday = None
        else:
            target_weekday = today.weekday()
        if target_weekday is not None:
            day = None
            for item in program.weekly_schedule:
                try:
                    item_weekday = int(item.get("weekday", int(item.get("day", 1)) - 1))
                except (TypeError, ValueError):
                    continue
                if item_weekday == target_weekday:
                    day = item
                    break
            if day and day.get("time"):
                ctx["plan_reminder"] = {
                    "date": today,
                    "time": day["time"],
                    "minutes": program.reminder_minutes,
                    "title_ar": day.get("title_ar") or day.get("title_en") or program.name,
                    "title_en": day.get("title_en") or day.get("title_ar") or program.name_en or program.name,
                    "title_fr": day.get("title_fr") or day.get("title_en") or program.name_fr or program.name,
                }
    return ctx
