from __future__ import annotations

from typing import Any

from django.db import transaction

from apps.audit.services import record_audit
from apps.core.publishing import PublicationStatus, build_unique_slug, sanitize_rich_html
from apps.wushu.models import Modality


def get_client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


@transaction.atomic
def create_modality(
    *,
    title: str,
    summary: str = "",
    body: str = "",
    video_url: str = "",
    sort_order: int = 0,
    status: str = PublicationStatus.DRAFT,
    published_at=None,
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> Modality:
    modality = Modality.objects.create(
        title=title.strip(),
        summary=summary.strip(),
        body=sanitize_rich_html(body),
        video_url=video_url.strip(),
        sort_order=sort_order,
        status=status,
        published_at=published_at,
        cover_image=cover_image,
    )
    record_audit(
        action="modality.create",
        actor=actor,
        object_type="Modality",
        object_id=modality.pk,
        message=f"Modalidade criada: {modality.title}",
        ip_address=ip_address,
    )
    return modality


@transaction.atomic
def update_modality(
    *,
    modality: Modality,
    data: dict[str, Any],
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> Modality:
    if "title" in data and data["title"]:
        modality.title = data["title"].strip()
        modality.slug = build_unique_slug(Modality, modality.title, exclude_pk=modality.pk)
    if "summary" in data:
        modality.summary = data["summary"].strip()
    if "body" in data:
        modality.body = sanitize_rich_html(data["body"])
    if "video_url" in data:
        modality.video_url = data["video_url"].strip()
    if "sort_order" in data and data["sort_order"] is not None:
        modality.sort_order = data["sort_order"]
    if "status" in data and data["status"]:
        modality.status = data["status"]
    if "published_at" in data and data["published_at"] is not None:
        modality.published_at = data["published_at"]
    if cover_image is not None:
        modality.cover_image = cover_image
    modality.save()
    record_audit(
        action="modality.update",
        actor=actor,
        object_type="Modality",
        object_id=modality.pk,
        message=f"Modalidade atualizada: {modality.title}",
        ip_address=ip_address,
    )
    return modality


@transaction.atomic
def delete_modality(*, modality: Modality, actor=None, ip_address: str | None = None) -> None:
    title = modality.title
    modality_id = modality.pk
    modality.delete()
    record_audit(
        action="modality.delete",
        actor=actor,
        object_type="Modality",
        object_id=modality_id,
        message=f"Modalidade removida: {title}",
        ip_address=ip_address,
    )
