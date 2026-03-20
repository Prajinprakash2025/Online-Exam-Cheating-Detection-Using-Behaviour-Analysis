from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.core.files.base import ContentFile

from .models import EvidenceSnapshot, ProctoringEvent, ProctoringSession, ScreenExitEvent
from .services.analyzer import BehaviorAnalyzer

analyzer = BehaviorAnalyzer()


def staff_required(user):
    return user.is_staff or user.is_superuser


@login_required
def ingest_frame(request, pk: int):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    session = get_object_or_404(ProctoringSession, pk=pk, student=request.user)
    frame_data = request.POST.get("frame")
    if not frame_data:
        return JsonResponse({"error": "missing frame"}, status=400)

    result = analyzer.analyze(frame_data)
    events_payload = []

    for event_type, message in result.events:
        event = ProctoringEvent.objects.create(
            session=session,
            event_type=event_type,
            message=message,
            severity=1,
        )
        session.event_count += 1
        session.flagged_events += 1
        events_payload.append({"type": event_type, "message": message})

    # Save annotated frame as evidence when events detected
    if result.annotated_frame:
        filename = timezone.now().strftime("evidence_%Y%m%d_%H%M%S.jpg")
        snapshot = EvidenceSnapshot(session=session)
        snapshot.image.save(filename, ContentFile(result.annotated_frame), save=True)

    # Flag session if threshold exceeded
    threshold = getattr(settings, "PROCTORING_EVENT_THRESHOLD", 3)
    if session.flagged_events >= threshold and session.status != "flagged":
        session.status = "flagged"

    session.save(update_fields=["event_count", "flagged_events", "status"])

    return JsonResponse(
        {
            "events": events_payload,
            "status": session.status,
            "flagged_events": session.flagged_events,
        }
    )


@login_required
def screen_exit(request, pk: int):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    session = get_object_or_404(ProctoringSession, pk=pk, student=request.user)
    ScreenExitEvent.objects.create(session=session, note="Tab/window blur detected")
    return JsonResponse({"ok": True})


@login_required
@user_passes_test(staff_required)
def dashboard(request):
    sessions = ProctoringSession.objects.select_related("exam", "student").order_by("-started_at")[:50]
    return render(request, "proctoring/dashboard.html", {"sessions": sessions})
