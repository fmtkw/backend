from __future__ import annotations

from typing import Any

from django.db import transaction

from apps.audit.services import record_audit
from apps.core.publishing import PublicationStatus, build_unique_slug, sanitize_rich_html
from apps.events.models import Event, EventAttachment


def get_client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


@transaction.atomic
def create_event(
    *,
    title: str,
    event_type: str,
    starts_at,
    ends_at,
    city: str,
    address: str = "",
    description: str = "",
    event_status: str = Event.EventStatus.CONFIRMED,
    status_override: bool = False,
    post_event_content: str = "",
    status: str = PublicationStatus.DRAFT,
    published_at=None,
    og_title: str = "",
    og_description: str = "",
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> Event:
    event = Event.objects.create(
        title=title.strip(),
        event_type=event_type,
        starts_at=starts_at,
        ends_at=ends_at,
        city=city.strip(),
        address=address.strip(),
        description=sanitize_rich_html(description),
        event_status=event_status,
        status_override=status_override,
        post_event_content=sanitize_rich_html(post_event_content),
        status=status,
        published_at=published_at,
        og_title=og_title.strip(),
        og_description=og_description.strip(),
        cover_image=cover_image,
    )
    record_audit(
        action="event.create",
        actor=actor,
        object_type="Event",
        object_id=event.pk,
        message=f"Evento criado: {event.title}",
        ip_address=ip_address,
    )
    return event


@transaction.atomic
def update_event(
    *,
    event: Event,
    data: dict[str, Any],
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> Event:
    if "title" in data and data["title"]:
        event.title = data["title"].strip()
        event.slug = build_unique_slug(Event, event.title, exclude_pk=event.pk)
    if "event_type" in data and data["event_type"]:
        event.event_type = data["event_type"]
    if "starts_at" in data and data["starts_at"] is not None:
        event.starts_at = data["starts_at"]
    if "ends_at" in data and data["ends_at"] is not None:
        event.ends_at = data["ends_at"]
    if "city" in data and data["city"]:
        event.city = data["city"].strip()
    if "address" in data:
        event.address = data["address"].strip()
    if "description" in data:
        event.description = sanitize_rich_html(data["description"])
    if "event_status" in data and data["event_status"]:
        event.event_status = data["event_status"]
    if "status_override" in data:
        event.status_override = data["status_override"]
    if "post_event_content" in data:
        event.post_event_content = sanitize_rich_html(data["post_event_content"])
    if "status" in data and data["status"]:
        event.status = data["status"]
    if "published_at" in data and data["published_at"] is not None:
        event.published_at = data["published_at"]
    if "og_title" in data:
        event.og_title = data["og_title"].strip()
    if "og_description" in data:
        event.og_description = data["og_description"].strip()
    if cover_image is not None:
        event.cover_image = cover_image
    event.save()
    record_audit(
        action="event.update",
        actor=actor,
        object_type="Event",
        object_id=event.pk,
        message=f"Evento atualizado: {event.title}",
        ip_address=ip_address,
    )
    return event


@transaction.atomic
def delete_event(*, event: Event, actor=None, ip_address: str | None = None) -> None:
    title = event.title
    event_id = event.pk
    event.delete()
    record_audit(
        action="event.delete",
        actor=actor,
        object_type="Event",
        object_id=event_id,
        message=f"Evento removido: {title}",
        ip_address=ip_address,
    )


@transaction.atomic
def create_event_attachment(
    *,
    event: Event,
    label: str,
    file,
    actor=None,
    ip_address: str | None = None,
) -> EventAttachment:
    attachment = EventAttachment.objects.create(
        event=event,
        label=label.strip(),
        file=file,
        original_filename=getattr(file, "name", ""),
        file_size=getattr(file, "size", 0) or 0,
        content_type=getattr(file, "content_type", ""),
    )
    record_audit(
        action="event_attachment.create",
        actor=actor,
        object_type="EventAttachment",
        object_id=attachment.pk,
        message=f"Anexo adicionado ao evento {event.title}: {attachment.label}",
        ip_address=ip_address,
    )
    return attachment


@transaction.atomic
def delete_event_attachment(
    *,
    attachment: EventAttachment,
    actor=None,
    ip_address: str | None = None,
) -> None:
    attachment_id = attachment.pk
    label = attachment.label
    event_title = attachment.event.title
    attachment.delete()
    record_audit(
        action="event_attachment.delete",
        actor=actor,
        object_type="EventAttachment",
        object_id=attachment_id,
        message=f"Anexo removido do evento {event_title}: {label}",
        ip_address=ip_address,
    )
