from __future__ import annotations

from rest_framework import serializers
from incidents.models import LogEvent, Incident


class LogEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = LogEvent
        fields = [
            "id",
            "ts",
            "source",
            "event_type",
            "actor",
            "ip",
            "message",
            "risk_score",
            "created_at",
        ]


class IncidentSerializer(serializers.ModelSerializer):
    triggering_event = LogEventSerializer(read_only=True)
    triggering_event_id = serializers.UUIDField(
        write_only=True, required=False, allow_null=True
    )

    class Meta:
        model = Incident
        fields = [
            "id",
            "opened_at",
            "updated_at",
            "title",
            "status",
            "severity",
            "why_summary",
            "rule_trace",
            "sequence_replay",
            "triggering_event",
            "triggering_event_id",
        ]

    def create(self, validated_data):
        triggering_event_id = validated_data.pop("triggering_event_id", None)
        incident = Incident.objects.create(**validated_data)
        if triggering_event_id:
            incident.triggering_event_id = triggering_event_id
            incident.save(update_fields=["triggering_event"])
        return incident

    def update(self, instance, validated_data):
        triggering_event_id = validated_data.pop("triggering_event_id", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if triggering_event_id is not None:
            instance.triggering_event_id = triggering_event_id
        instance.save()
        return instance
