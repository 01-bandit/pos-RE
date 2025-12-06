"""Helpers to write audit logs consistently."""

from __future__ import annotations

from typing import Any

from django.db import transaction

from apps.common.models import AuditLog


@transaction.atomic
def record_audit(*, actor, action: str, entity: str, entity_id: str, metadata: dict[str, Any] | None = None) -> AuditLog:
    return AuditLog.objects.create(
        actor=actor,
        action=action,
        entity=entity,
        entity_id=str(entity_id),
        metadata=metadata or {},
    )
