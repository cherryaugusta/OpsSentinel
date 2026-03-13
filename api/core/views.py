from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from django.conf import settings
from django.db import connection
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

import redis


@dataclass(frozen=True)
class DependencyStatus:
    ok: bool
    detail: str


def _check_db() -> DependencyStatus:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1;")
            row = cursor.fetchone()
        if row and row[0] == 1:
            return DependencyStatus(ok=True, detail="db_ok")
        return DependencyStatus(ok=False, detail="db_unexpected_result")
    except Exception as exc:
        return DependencyStatus(ok=False, detail=f"db_error:{type(exc).__name__}")


def _check_redis() -> DependencyStatus:
    try:
        r = redis.Redis.from_url(
            settings.REDIS_URL, socket_connect_timeout=1, socket_timeout=1
        )
        pong = r.ping()
        if pong is True:
            return DependencyStatus(ok=True, detail="redis_ok")
        return DependencyStatus(ok=False, detail="redis_no_pong")
    except Exception as exc:
        return DependencyStatus(ok=False, detail=f"redis_error:{type(exc).__name__}")


class HealthCheckView(APIView):
    authentication_classes: list = []
    permission_classes: list = []

    def get(self, request, *args, **kwargs):
        db = _check_db()
        rd = _check_redis()
        overall_ok = db.ok and rd.ok

        payload: Dict[str, Any] = {
            "service": "opssentinel_api",
            "time_utc": timezone.now().isoformat(),
            "dependencies": {
                "database": {"ok": db.ok, "detail": db.detail},
                "redis": {"ok": rd.ok, "detail": rd.detail},
            },
        }
        return Response(
            payload,
            status=(
                status.HTTP_200_OK
                if overall_ok
                else status.HTTP_503_SERVICE_UNAVAILABLE
            ),
        )
