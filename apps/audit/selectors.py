from apps.audit.models import AuditLog


def list_audit_logs(*, object_type: str | None = None, object_id: str | None = None):
    qs = AuditLog.objects.all()
    if object_type:
        qs = qs.filter(object_type=object_type)
    if object_id:
        qs = qs.filter(object_id=str(object_id))
    return qs
