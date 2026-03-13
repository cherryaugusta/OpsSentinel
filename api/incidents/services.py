from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import List, Dict, Any

from django.utils import timezone
from incidents.models import LogEvent, Incident, Severity, IncidentStatus


@dataclass(frozen=True)
class AnomalyDecision:
    should_open_incident: bool
    title: str
    severity: str
    why_summary: str
    rule_trace: Dict[str, Any]
    sequence_replay: List[Dict[str, Any]]


def simple_rules_anomaly_detector(latest_event: LogEvent) -> AnomalyDecision:
    now = timezone.now()
    window_start = now - timedelta(minutes=5)

    same_type_count = LogEvent.objects.filter(
        event_type=latest_event.event_type,
        ts__gte=window_start,
    ).count()

    spike = same_type_count >= 25
    impossible_travel = (
        latest_event.event_type == "LOGIN" and latest_event.risk_score >= 0.85
    )
    suspicious_token = (
        latest_event.event_type == "TOKEN"
        and "refresh" in latest_event.message.lower()
        and latest_event.risk_score >= 0.7
    )

    triggers = {
        "spike_5m_ge_25": spike,
        "impossible_travel_risk_ge_0_85": impossible_travel,
        "suspicious_refresh_token_risk_ge_0_7": suspicious_token,
    }

    fired = [k for k, v in triggers.items() if v]

    if not fired:
        return AnomalyDecision(
            should_open_incident=False,
            title="",
            severity=Severity.LOW,
            why_summary="",
            rule_trace=triggers,
            sequence_replay=[],
        )

    sev = Severity.MEDIUM
    if impossible_travel or suspicious_token:
        sev = Severity.HIGH
    if impossible_travel and spike:
        sev = Severity.CRITICAL

    replay = list(
        LogEvent.objects.filter(ts__gte=window_start)
        .order_by("-ts")
        .values("ts", "source", "event_type", "actor", "ip", "message", "risk_score")[
            :50
        ]
    )

    return AnomalyDecision(
        should_open_incident=True,
        title=f"Anomaly detected: {', '.join(fired)}",
        severity=sev,
        why_summary=f"Rules fired: {', '.join(fired)} within last 5 minutes.",
        rule_trace=triggers,
        sequence_replay=replay,
    )


def open_incident_for_event(event: LogEvent) -> Incident | None:
    decision = simple_rules_anomaly_detector(event)
    if not decision.should_open_incident:
        return None

    incident = Incident.objects.create(
        title=decision.title,
        severity=decision.severity,
        status=IncidentStatus.OPEN,
        why_summary=decision.why_summary,
        rule_trace=decision.rule_trace,
        sequence_replay=decision.sequence_replay,
        triggering_event=event,
    )
    return incident
