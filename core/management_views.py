from datetime import timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import (
    AIRequestLog,
    AdminAuditLog,
    CommunityPost,
    Exercise,
    Food,
    Meal,
    Subscription,
    TrainingProgram,
    WorkoutLog,
)


ROLE_AREAS = {
    "User Manager": {"dashboard", "users"},
    "Content Manager": {"dashboard", "exercises", "programs", "foods"},
    "Moderator": {"dashboard", "community"},
    "Support Agent": {"dashboard", "users", "community"},
    "Finance Manager": {"dashboard", "users"},
    "Analyst": {"dashboard", "ai", "audit", "users", "exercises", "programs", "foods", "community"},
}

ROLE_WRITE_AREAS = {
    "User Manager": {"users"},
    "Content Manager": {"exercises", "programs", "foods"},
    "Moderator": {"community"},
    "Finance Manager": {"users"},
}


def can_manage(user, area, write=False):
    if not user.is_authenticated or not user.is_staff:
        return False
    if user.is_superuser:
        return True
    groups = set(user.groups.values_list("name", flat=True))
    if write:
        return any(area in ROLE_WRITE_AREAS.get(group, set()) for group in groups)
    return any(area in ROLE_AREAS.get(group, set()) for group in groups)


def management_access(area="dashboard", write=False):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(request, *args, **kwargs):
            if not can_manage(request.user, area, write=write):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapped

    return decorator


def management_context(request, active):
    areas = ["dashboard", "users", "exercises", "programs", "foods", "community", "ai", "audit"]
    return {
        "management_active": active,
        "management_permissions": {area: can_manage(request.user, area) for area in areas},
    }


def audit(request, action, target, reason, metadata=None):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip()
    AdminAuditLog.objects.create(
        actor=request.user,
        action=action,
        target_type=target.__class__.__name__,
        target_id=str(getattr(target, "pk", "")),
        target_label=str(target)[:200],
        reason=reason[:300],
        metadata=metadata or {},
        ip_address=forwarded or request.META.get("REMOTE_ADDR"),
    )


def verify_sensitive_action(request):
    password = request.POST.get("admin_password", "")
    if not password or not request.user.check_password(password):
        messages.error(request, "أعد إدخال كلمة مرورك لتأكيد العملية الحساسة.")
        return False
    return True


@management_access("dashboard")
def dashboard(request):
    today = timezone.localdate()
    month_start = today - timedelta(days=29)
    active_users = User.objects.filter(
        Q(workoutlog__date__gte=today - timedelta(days=6)) | Q(meal__date__gte=today - timedelta(days=6))
    ).distinct().count()
    activity = []
    for offset in range(29, -1, -1):
        date = today - timedelta(days=offset)
        activity.append(
            {
                "date": date,
                "workouts": WorkoutLog.objects.filter(date=date).count(),
                "meals": Meal.objects.filter(date=date).count(),
            }
        )
    max_activity = max((item["workouts"] + item["meals"] for item in activity), default=1) or 1
    for item in activity:
        item["height"] = round(((item["workouts"] + item["meals"]) / max_activity) * 100)

    q = request.GET.get("q", "").strip()
    search_results = None
    if q:
        search_results = {
            "users": User.objects.filter(Q(username__icontains=q) | Q(email__icontains=q))[:5],
            "exercises": Exercise.objects.filter(Q(name__icontains=q) | Q(name_ar__icontains=q))[:5],
            "foods": Food.objects.filter(Q(name__icontains=q) | Q(name_en__icontains=q) | Q(name_fr__icontains=q))[:5],
        }

    context = {
        **management_context(request, "dashboard"),
        "active_users": active_users,
        "new_users": User.objects.filter(date_joined__date__gte=month_start).count(),
        "workouts_today": WorkoutLog.objects.filter(date=today).count(),
        "meals_today": Meal.objects.filter(date=today).count(),
        "ai_success": AIRequestLog.objects.filter(created_at__date=today, status="success").count(),
        "ai_failed": AIRequestLog.objects.filter(created_at__date=today, status="failed").count(),
        "pro_subscriptions": Subscription.objects.filter(is_active=True, plan__in=["Pro", "Coach"]).count(),
        "moderation_queue": CommunityPost.objects.filter(status="hidden").count(),
        "activity": activity,
        "search_results": search_results,
        "query": q,
        "recent_audits": AdminAuditLog.objects.select_related("actor")[:8] if can_manage(request.user, "audit") else [],
    }
    return render(request, "management/dashboard.html", context)


@management_access("users")
def users(request):
    q = request.GET.get("q", "").strip()
    plan = request.GET.get("plan", "").strip()
    status = request.GET.get("status", "").strip()
    queryset = User.objects.select_related("profile", "subscription").order_by("-date_joined")
    if q:
        queryset = queryset.filter(
            Q(username__icontains=q) | Q(email__icontains=q) | Q(profile__full_name__icontains=q)
        )
    if plan:
        queryset = queryset.filter(subscription__plan=plan)
    if status == "active":
        queryset = queryset.filter(is_active=True)
    elif status == "disabled":
        queryset = queryset.filter(is_active=False)
    context = {
        **management_context(request, "users"),
        "items": queryset[:100],
        "query": q,
        "plan": plan,
        "status": status,
        "can_write": can_manage(request.user, "users", write=True),
    }
    return render(request, "management/users.html", context)


@management_access("users", write=True)
@require_POST
def user_action(request, user_id):
    target = get_object_or_404(User.objects.select_related("subscription"), pk=user_id)
    reason = request.POST.get("reason", "").strip()
    action = request.POST.get("action", "").strip()
    if len(reason) < 3:
        messages.error(request, "سبب العملية مطلوب.")
        return redirect("management:users")
    if not verify_sensitive_action(request):
        return redirect("management:users")
    if target == request.user and action == "toggle_active":
        messages.error(request, "لا يمكنك تعطيل حسابك من هذه الصفحة.")
        return redirect("management:users")
    if target.is_superuser and not request.user.is_superuser:
        raise PermissionDenied

    if action == "toggle_active":
        groups = set(request.user.groups.values_list("name", flat=True))
        if not request.user.is_superuser and "User Manager" not in groups:
            raise PermissionDenied
        before = target.is_active
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        audit(request, "user.activation_changed", target, reason, {"before": before, "after": target.is_active})
        messages.success(request, "تم تحديث حالة الحساب.")
    elif action == "change_plan":
        subscription, _ = Subscription.objects.get_or_create(user=target)
        new_plan = request.POST.get("plan")
        if new_plan not in dict(Subscription.PLANS):
            messages.error(request, "الخطة غير صالحة.")
            return redirect("management:users")
        before = subscription.plan
        subscription.plan = new_plan
        subscription.is_active = new_plan != "Free"
        subscription.save(update_fields=["plan", "is_active"])
        audit(request, "subscription.changed", target, reason, {"before": before, "after": new_plan})
        messages.success(request, "تم تغيير الاشتراك وتسجيل العملية.")
    return redirect("management:users")


@management_access("exercises")
def exercises(request):
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    queryset = Exercise.objects.order_by("name")
    if q:
        queryset = queryset.filter(Q(name__icontains=q) | Q(name_ar__icontains=q) | Q(target_muscles__icontains=q))
    if status:
        queryset = queryset.filter(status=status)
    return render(
        request,
        "management/exercises.html",
        {
            **management_context(request, "exercises"),
            "items": queryset[:150],
            "query": q,
            "status": status,
            "can_write": can_manage(request.user, "exercises", write=True),
        },
    )


@management_access("exercises", write=True)
@require_POST
def exercise_status(request, exercise_id):
    item = get_object_or_404(Exercise, pk=exercise_id)
    new_status = request.POST.get("status")
    reason = request.POST.get("reason", "").strip()
    if new_status not in dict(Exercise.STATUSES) or len(reason) < 3:
        messages.error(request, "اختر حالة واكتب سببًا واضحًا.")
        return redirect("management:exercises")
    if not verify_sensitive_action(request):
        return redirect("management:exercises")
    before = item.status
    item.status = new_status
    item.save(update_fields=["status"])
    audit(request, "exercise.status_changed", item, reason, {"before": before, "after": new_status})
    messages.success(request, "تم تحديث حالة التمرين.")
    return redirect("management:exercises")


@management_access("programs")
def programs(request):
    queryset = TrainingProgram.objects.annotate(member_count=Count("active_profiles")).order_by("-member_count", "name")
    return render(
        request,
        "management/programs.html",
        {**management_context(request, "programs"), "items": queryset, "can_write": can_manage(request.user, "programs", write=True)},
    )


@management_access("foods")
def foods(request):
    q = request.GET.get("q", "").strip()
    queryset = Food.objects.order_by("name")
    if q:
        queryset = queryset.filter(Q(name__icontains=q) | Q(name_en__icontains=q) | Q(name_fr__icontains=q))
    return render(
        request,
        "management/foods.html",
        {**management_context(request, "foods"), "items": queryset[:200], "query": q, "can_write": can_manage(request.user, "foods", write=True)},
    )


@management_access("community")
def community(request):
    status = request.GET.get("status", "").strip()
    queryset = CommunityPost.objects.select_related("user").annotate(
        like_count=Count("likes"), comment_count=Count("comments")
    )
    if status:
        queryset = queryset.filter(status=status)
    return render(
        request,
        "management/community.html",
        {
            **management_context(request, "community"),
            "items": queryset[:100],
            "status": status,
            "can_write": can_manage(request.user, "community", write=True),
        },
    )


@management_access("community", write=True)
@require_POST
def moderate_post(request, post_id):
    item = get_object_or_404(CommunityPost, pk=post_id)
    new_status = request.POST.get("status")
    reason = request.POST.get("reason", "").strip()
    if new_status not in dict(CommunityPost.STATUSES) or len(reason) < 3:
        messages.error(request, "الحالة والسبب مطلوبان.")
        return redirect("management:community")
    if not verify_sensitive_action(request):
        return redirect("management:community")
    before = item.status
    item.status = new_status
    item.moderation_note = reason
    item.save(update_fields=["status", "moderation_note"])
    audit(request, "community.post_moderated", item, reason, {"before": before, "after": new_status})
    messages.success(request, "تم تحديث المحتوى وتسجيل العملية.")
    return redirect("management:community")


@management_access("ai")
def ai_center(request):
    since = timezone.now() - timedelta(days=30)
    logs = AIRequestLog.objects.select_related("user").filter(created_at__gte=since)
    context = {
        **management_context(request, "ai"),
        "logs": logs[:100],
        "success_count": logs.filter(status="success").count(),
        "failed_count": logs.filter(status="failed").count(),
        "estimated_cost": logs.aggregate(total=Sum("estimated_cost"))["total"] or 0,
        "by_type": logs.values("request_type").annotate(total=Count("id")).order_by("-total"),
    }
    return render(request, "management/ai.html", context)


@management_access("audit")
def audit_logs(request):
    q = request.GET.get("q", "").strip()
    queryset = AdminAuditLog.objects.select_related("actor")
    if q:
        queryset = queryset.filter(
            Q(action__icontains=q) | Q(target_label__icontains=q) | Q(reason__icontains=q) | Q(actor__username__icontains=q)
        )
    return render(
        request,
        "management/audit.html",
        {**management_context(request, "audit"), "items": queryset[:200], "query": q},
    )
