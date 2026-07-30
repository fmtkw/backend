import pytest

from apps.audit.models import AuditLog
from apps.audit.services import record_audit


@pytest.mark.django_db
def test_audit_log_is_append_only(django_user_model):
    user = django_user_model.objects.create_user(
        email="admin@fkfmt.test",
        password="Str0ngPass!",
        name="Admin",
        role="admin",
    )
    entry = record_audit(
        action="membership.approved",
        actor=user,
        object_type="AffiliationRequest",
        object_id=1,
        message="Aprovado",
        payload={"status": "aprovado"},
    )

    with pytest.raises(ValueError):
        entry.message = "alterado"
        entry.save()

    with pytest.raises(ValueError):
        entry.delete()

    assert AuditLog.objects.count() == 1
