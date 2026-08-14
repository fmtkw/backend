from __future__ import annotations

from django.db.models import QuerySet

from apps.core.publishing import public_publication_q
from apps.wushu.models import Modality


def modalities_public_queryset() -> QuerySet[Modality]:
    return Modality.objects.filter(public_publication_q())


def modality_by_slug_public(*, slug: str) -> Modality | None:
    return modalities_public_queryset().filter(slug=slug).first()
