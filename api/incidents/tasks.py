from __future__ import annotations

from celery import shared_task
from django.utils import timezone
from incidents.models import LogEvent
from incidents.services import open_incident_for_event


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=5)
def evaluate_latest_events(self, limit: int = 50) -> int:
    opened = 0
    qs = LogEvent.objects.filter(ts__lte=timezone.now()).order_by("-ts")[:limit]
    for e in qs:
        inc = open_incident_for_event(e)
        if inc:
            opened += 1
    return opened
