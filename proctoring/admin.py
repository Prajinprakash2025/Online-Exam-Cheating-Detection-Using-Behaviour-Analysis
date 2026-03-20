from django.contrib import admin

from .models import EvidenceSnapshot, ProctoringEvent, ProctoringSession, ScreenExitEvent


class ProctoringEventInline(admin.TabularInline):
    model = ProctoringEvent
    extra = 0
    readonly_fields = ("event_type", "message", "severity", "created_at")


@admin.register(ProctoringSession)
class ProctoringSessionAdmin(admin.ModelAdmin):
    list_display = ("exam", "student", "status", "event_count", "flagged_events", "started_at", "ended_at")
    list_filter = ("status", "exam")
    search_fields = ("student__username", "exam__title")
    inlines = [ProctoringEventInline]


@admin.register(ProctoringEvent)
class ProctoringEventAdmin(admin.ModelAdmin):
    list_display = ("session", "event_type", "severity", "created_at")
    list_filter = ("event_type", "severity")
    search_fields = ("session__student__username",)


@admin.register(EvidenceSnapshot)
class EvidenceSnapshotAdmin(admin.ModelAdmin):
    list_display = ("session", "label", "created_at")
    search_fields = ("session__student__username",)


@admin.register(ScreenExitEvent)
class ScreenExitEventAdmin(admin.ModelAdmin):
    list_display = ("session", "occurred_at")
    list_filter = ("occurred_at",)
