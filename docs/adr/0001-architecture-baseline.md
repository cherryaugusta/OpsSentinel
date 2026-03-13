# 0001 — Baseline architecture: Django + DRF + OpenAPI + Channels + Celery, Angular strict

## Status
Accepted

## Context
OpsSentinel is a portfolio-grade system targeting London FinTech expectations:
- security-by-design defaults
- auditability and deterministic detection baselines
- enterprise-grade type safety (strict TypeScript; typed Python checks)
- real-time incident console patterns

## Decision
- Backend: Django + DRF, OpenAPI via drf-spectacular, WebSockets via Channels, jobs via Celery.
- Data stores: Postgres for persistence; Redis for broker/cache/channels layer.
- Frontend: Angular with strict TypeScript and typed service contracts.
- DevSecOps: pre-commit hooks, dependency auditing, linting, and CI-ready commands.

## Consequences
- Deterministic baseline detection is explainable and audit-friendly.
- ML can be introduced later behind governance controls and evaluation artifacts.
Done means
