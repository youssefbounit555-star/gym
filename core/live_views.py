import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .coaching import create_live_session, finish_live_session
from .models import Exercise, MachineProgress, PersonalRecord, SessionExercise, SessionSet, WorkoutLog, WorkoutPlanEvent, WorkoutSession


@login_required
@require_POST
def start_live_workout(request):
    requested_day = request.POST.get("day")
    try:
        requested_day = int(requested_day) if requested_day else None
    except ValueError:
        requested_day = None
    session = create_live_session(request.user, requested_day=requested_day)
    return redirect("live_workout", session_id=session.pk)


@login_required
def live_workout(request, session_id):
    session = get_object_or_404(
        WorkoutSession.objects.select_related("program", "readiness"),
        pk=session_id,
        user=request.user,
    )
    session_exercises = list(
        session.session_exercises.select_related("exercise", "alternative_exercise").prefetch_related("sets")
    )
    for item in session_exercises:
        item.previous_log = WorkoutLog.objects.filter(user=request.user, exercise=item.exercise).first()
        item.next_set_number = item.sets.count() + 1
        item.current_best = PersonalRecord.objects.filter(
            user=request.user, exercise=item.exercise, record_type="max_weight"
        ).order_by("-weight_kg").first()
    return render(
        request,
        "core/live_workout.html",
        {"session": session, "session_exercises": session_exercises, "section": "record"},
    )


@login_required
@require_POST
def log_live_set(request, session_id):
    session = get_object_or_404(WorkoutSession, pk=session_id, user=request.user, status="active")
    try:
        payload = json.loads(request.body or "{}") if request.content_type == "application/json" else request.POST
        session_exercise_id = int(payload.get("session_exercise_id"))
        set_number = int(payload.get("set_number"))
        weight = Decimal(str(payload.get("weight_kg", "0")))
        reps = int(payload.get("reps"))
        rpe_raw = payload.get("rpe")
        rpe = Decimal(str(rpe_raw)) if rpe_raw not in (None, "") else None
    except (TypeError, ValueError, InvalidOperation, json.JSONDecodeError):
        return JsonResponse({"ok": False, "error": "بيانات المجموعة غير صالحة."}, status=400)

    session_exercise = get_object_or_404(
        SessionExercise,
        pk=session_exercise_id,
        session=session,
    )
    if not 1 <= set_number <= 30 or not 1 <= reps <= 500 or not 0 <= weight <= 1000:
        return JsonResponse({"ok": False, "error": "القيم خارج الحدود المسموحة."}, status=400)
    if rpe is not None and not Decimal("1") <= rpe <= Decimal("10"):
        return JsonResponse({"ok": False, "error": "RPE يجب أن يكون بين 1 و10."}, status=400)

    logged_set, _ = SessionSet.objects.update_or_create(
        session_exercise=session_exercise,
        set_number=set_number,
        defaults={"weight_kg": weight, "reps": reps, "rpe": rpe},
    )
    session_volume = sum(
        (item.volume for item in SessionSet.objects.filter(session_exercise__session=session)),
        Decimal("0"),
    )
    session.total_volume = session_volume
    session.save(update_fields=["total_volume"])
    record = PersonalRecord.objects.filter(
        user=request.user,
        exercise=session_exercise.exercise,
        record_type="max_weight",
    ).order_by("-weight_kg").first()
    projected_pr = not record or weight > (record.weight_kg or 0)
    return JsonResponse(
        {
            "ok": True,
            "set_id": logged_set.pk,
            "set_number": set_number,
            "volume": float(logged_set.volume),
            "session_volume": float(session_volume),
            "projected_pr": projected_pr,
        }
    )


@login_required
@require_POST
def swap_live_exercise(request, session_id, exercise_id):
    session = get_object_or_404(WorkoutSession, pk=session_id, user=request.user, status="active")
    session_exercise = get_object_or_404(SessionExercise, pk=exercise_id, session=session)
    current = session_exercise.exercise
    target = current.target_muscles_en or current.target_muscles
    alternative = (
        Exercise.objects.filter(status="published")
        .filter(target_muscles_en__icontains=target.split(",")[0].strip())
        .exclude(pk=current.pk)
        .order_by("equipment", "name")
        .first()
    )
    if alternative is None:
        messages.warning(request, "لا يوجد بديل مناسب منشور لهذا التمرين.")
    else:
        session_exercise.alternative_exercise = current
        session_exercise.exercise = alternative
        progress = MachineProgress.objects.filter(user=request.user, exercise=alternative).first()
        session_exercise.suggested_weight = progress.suggested_next_weight if progress else 0
        session_exercise.save(update_fields=["exercise", "alternative_exercise", "suggested_weight"])
        messages.success(request, f"تم استبدال التمرين بـ {alternative.name_ar or alternative.name}.")
    return redirect("live_workout", session_id=session.pk)


@login_required
@require_POST
def finish_live_workout(request, session_id):
    session = get_object_or_404(WorkoutSession, pk=session_id, user=request.user)
    new_records = finish_live_session(session)
    if session.program and not session.program.is_template and session.program.user_id == request.user.id:
        today = timezone.localdate()
        moved_event = next(
            (
                event
                for event in WorkoutPlanEvent.objects.filter(
                    user=request.user,
                    program=session.program,
                    scheduled_date=today,
                    status="postponed",
                )
                if event.original_date.weekday() + 1 == session.day_number
            ),
            None,
        )
        original_date = moved_event.original_date if moved_event else today
        WorkoutPlanEvent.objects.update_or_create(
            user=request.user,
            program=session.program,
            original_date=original_date,
            defaults={"scheduled_date": today, "status": "completed"},
        )
    if new_records:
        messages.success(request, "أرقام شخصية جديدة: " + "، ".join(new_records))
    messages.success(request, "اكتملت الحصة وحُفظت كل المجموعات في سجل تقدمك.")
    return redirect("dashboard")
