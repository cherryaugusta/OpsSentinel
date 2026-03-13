from __future__ import annotations

import uuid
from django.db import models


class Severity(models.TextChoices):
    LOW = "LOW", "Low"
    MEDIUM = "MEDIUM", "Medium"
    HIGH = "HIGH", "High"
    CRITICAL = "CRITICAL", "Critical"


class IncidentStatus(models.TextChoices):
    OPEN = "OPEN", "Open"
    TRIAGED = "TRIAGED", "Triaged"
    MITIGATED = "MITIGATED", "Mitigated"
    CLOSED = "CLOSED", "Closed"


class LogEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ts = models.DateTimeField(db_index=True)
    source = models.CharField(max_length=64)
    event_type = models.CharField(max_length=64)
    actor = models.CharField(max_length=128, blank=True, default="")
    ip = models.GenericIPAddressField(null=True, blank=True)
    message = models.TextField()
    risk_score = models.FloatField(default=0.0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["-ts"]),
            models.Index(fields=["source", "event_type"]),
        ]


class Incident(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    opened_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    title = models.CharField(max_length=200)

    status = models.CharField(
        max_length=16,
        choices=IncidentStatus.choices,
        default=IncidentStatus.OPEN,
    )

    severity = models.CharField(
        max_length=16,
        choices=Severity.choices,
        default=Severity.MEDIUM,
    )

    why_summary = models.TextField(default="", blank=True)
    rule_trace = models.JSONField(default=dict, blank=True)
    sequence_replay = models.JSONField(default=list, blank=True)

    triggering_event = models.ForeignKey(
        LogEvent,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="triggered_incidents",
    )

    class Meta:
        indexes = [
            models.Index(fields=["-opened_at"]),
            models.Index(fields=["status", "severity"]),
        ]
