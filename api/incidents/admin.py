from django.contrib import admin
from incidents.models import LogEvent, Incident


@admin.register(LogEvent)
class LogEventAdmin(admin.ModelAdmin):
    list_display = ("ts", "source", "event_type", "actor", "ip", "risk_score")
    search_fields = ("source", "event_type", "actor", "message")
    list_filter = ("source", "event_type")


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ("opened_at", "title", "status", "severity")
    search_fields = ("title", "why_summary")
    list_filter = ("status", "severity")
