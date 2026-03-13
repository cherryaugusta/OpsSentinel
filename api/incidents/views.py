from __future__ import annotations

import logging

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from incidents.models import LogEvent, Incident
from incidents.serializers import LogEventSerializer, IncidentSerializer
from incidents.services import open_incident_for_event

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


logger = logging.getLogger(__name__)


def _safe_group_send(group_name: str, event_type: str, payload: dict) -> None:
    try:
        channel_layer = get_channel_layer()
        if channel_layer is None:
            logger.warning("Channel layer unavailable; skipping websocket publish.")
            return

        async_to_sync(channel_layer.group_send)(
            group_name,
            {"type": event_type, "payload": payload},
        )
    except Exception as exc:
        logger.warning("WebSocket publish failed: %s", type(exc).__name__)


class LogEventViewSet(viewsets.ModelViewSet):
    queryset = LogEvent.objects.all().order_by("-ts")
    serializer_class = LogEventSerializer
    permission_classes = [AllowAny]

    @action(detail=True, methods=["post"])
    def evaluate(self, request, pk=None):
        event = self.get_object()
        incident = open_incident_for_event(event)

        payload = LogEventSerializer(event).data
        _safe_group_send("live_events", "live.event", payload)

        if incident:
            inc_payload = IncidentSerializer(incident).data
            _safe_group_send("live_incidents", "live.incident", inc_payload)
            return Response(
                {"opened_incident": inc_payload}, status=status.HTTP_201_CREATED
            )

        return Response({"opened_incident": None}, status=status.HTTP_200_OK)


class IncidentViewSet(viewsets.ModelViewSet):
    queryset = Incident.objects.all().order_by("-opened_at")
    serializer_class = IncidentSerializer
    permission_classes = [AllowAny]
