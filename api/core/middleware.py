from __future__ import annotations

import uuid
from contextvars import ContextVar
from typing import Optional

from django.conf import settings
from django.http import HttpRequest, HttpResponse


_CORRELATION_ATTR = "correlation_id"
_correlation_id_ctx: ContextVar[str] = ContextVar("correlation_id", default="")


class CorrelationIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.header_name = getattr(
            settings, "CORRELATION_ID_HEADER", "X-Correlation-ID"
        )

    def __call__(self, request: HttpRequest) -> HttpResponse:
        incoming = request.headers.get(self.header_name)
        cid = str(_parse_uuid(incoming) or uuid.uuid4())

        setattr(request, _CORRELATION_ATTR, cid)
        token = _correlation_id_ctx.set(cid)

        try:
            response = self.get_response(request)
            response[self.header_name] = cid
            return response
        finally:
            _correlation_id_ctx.reset(token)


def get_correlation_id(request: HttpRequest) -> str:
    return getattr(request, _CORRELATION_ATTR, "")


def get_current_correlation_id() -> str:
    return _correlation_id_ctx.get("")


def _parse_uuid(value: Optional[str]) -> Optional[uuid.UUID]:
    if not value:
        return None
    try:
        return uuid.UUID(value)
    except (ValueError, AttributeError, TypeError):
        return None


class CorrelationIdLogFilter:
    def filter(self, record) -> bool:
        record.correlation_id = get_current_correlation_id()
        return True
