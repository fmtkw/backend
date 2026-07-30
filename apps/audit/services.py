from __future__ import annotations

from typing import Any

from apps.audit.models import AuditLog
from apps.core.logging import get_request_id


def record_audit(
    *,
    action: str,
    actor=None,
    object_type: str = "",
    object_id: str | int = "",
    message: str = "",
    payload: dict[str, Any] | None = None,
    ip_address: str | None = None,
) -> AuditLog:
    return AuditLog.objects.create(
        actor=actor,
        action=action,
        object_type=object_type,
        object_id=str(object_id) if object_id != "" else "",
        message=message,
        payload=payload or {},
        ip_address=ip_address,
        request_id=get_request_id(),
    )
