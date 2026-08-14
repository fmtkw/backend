from __future__ import annotations

import uuid
from pathlib import Path

import nh3
from django.db import models
from django.db.models import Q
from django.utils import timezone
from django.utils.text import slugify


class PublicationStatus(models.TextChoices):
    DRAFT = "draft", "Rascunho"
    SCHEDULED = "scheduled", "Agendada"
    PUBLISHED = "published", "Publicada"


ALLOWED_RICH_TAGS = {
    "p",
    "br",
    "strong",
    "em",
    "u",
    "ul",
    "ol",
    "li",
    "a",
    "h2",
    "h3",
    "h4",
    "blockquote",
}

ALLOWED_RICH_ATTRIBUTES = {
    "a": {"href", "title", "target"},
}


def sanitize_rich_html(value: str) -> str:
    if not value:
        return ""
    return nh3.clean(
        value,
        tags=ALLOWED_RICH_TAGS,
        attributes=ALLOWED_RICH_ATTRIBUTES,
        url_schemes={"http", "https", "mailto"},
        link_rel="noopener noreferrer",
    )


def build_upload_to(folder: str):
    def upload_to(instance, filename: str) -> str:
        extension = Path(filename).suffix.lower()
        return f"{folder}/{uuid.uuid4().hex}{extension}"

    return upload_to


def build_unique_slug(model, title: str, *, exclude_pk: int | None = None) -> str:
    base = slugify(title) or "item"
    slug = base
    counter = 2
    queryset = model.all_objects.filter(slug=slug)
    if exclude_pk:
        queryset = queryset.exclude(pk=exclude_pk)
    while queryset.exists():
        slug = f"{base}-{counter}"
        counter += 1
        queryset = model.all_objects.filter(slug=slug)
        if exclude_pk:
            queryset = queryset.exclude(pk=exclude_pk)
    return slug


def public_publication_q(*, prefix: str = "") -> Q:
    now = timezone.now()
    status_field = f"{prefix}status"
    published_at_field = f"{prefix}published_at"
    return Q(**{status_field: PublicationStatus.PUBLISHED}) | Q(
        **{
            status_field: PublicationStatus.SCHEDULED,
            f"{published_at_field}__lte": now,
        }
    )


def is_publicly_visible(*, status: str, published_at) -> bool:
    now = timezone.now()
    if status == PublicationStatus.PUBLISHED:
        return True
    if status == PublicationStatus.SCHEDULED and published_at and published_at <= now:
        return True
    return False
