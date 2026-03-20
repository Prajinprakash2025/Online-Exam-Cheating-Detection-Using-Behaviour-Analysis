from django.conf import settings
from django.contrib.auth.models import User
from django.db import models


class ProctoringSession(models.Model):
    STATUS_CHOICES = [
        ("running", "Running"),
        ("flagged", "Flagged"),
        ("completed", "Completed"),
    ]

    exam = models.ForeignKey("exams.Exam", on_delete=models.CASCADE, related_name="proctoring_sessions")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="proctoring_sessions")
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="running")
    event_count = models.PositiveIntegerField(default=0)
    flagged_events = models.PositiveIntegerField(default=0)

    def __str__(self) -> str:
        return f"{self.exam} - {self.student}"

    def mark_completed(self):
        from django.utils import timezone

        self.status = "completed"
        self.ended_at = timezone.now()
        self.save(update_fields=["status", "ended_at"])

    @property
    def is_flagged(self) -> bool:
        return self.status == "flagged"


class ProctoringEvent(models.Model):
    EVENT_TYPES = [
        ("face_absent", "Face Absent"),
        ("multi_face", "Multiple Faces"),
        ("gaze_away", "Gaze Away"),
        ("head_pose", "Head Pose Anomaly"),
        ("screen_exit", "Screen Exit / Window Blur"),
        ("mobile_detected", "Mobile Phone Detected"),
        ("other", "Other"),
    ]

    session = models.ForeignKey(ProctoringSession, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(max_length=50, choices=EVENT_TYPES)
    message = models.CharField(max_length=255, blank=True)
    severity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    frame_image = models.ImageField(upload_to="proctoring/events/", null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.get_event_type_display()} ({self.session})"


class EvidenceSnapshot(models.Model):
    session = models.ForeignKey(ProctoringSession, on_delete=models.CASCADE, related_name="snapshots")
    image = models.ImageField(upload_to="proctoring/snapshots/")
    label = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Snapshot for {self.session}"


class ScreenExitEvent(models.Model):
    """Optional tracking when the exam tab loses focus repeatedly."""

    session = models.ForeignKey(ProctoringSession, on_delete=models.CASCADE, related_name="screen_exits")
    occurred_at = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=200, blank=True)

    def __str__(self) -> str:
        return f"Screen exit {self.occurred_at} ({self.session})"
