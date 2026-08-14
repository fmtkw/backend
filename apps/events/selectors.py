from __future__ import annotations

from django.db.models import Q, QuerySet
from django.utils import timezone

from apps.core.publishing import public_publication_q
from apps.events.models import Event


def events_public_queryset() -> QuerySet[Event]:
    return Event.objects.filter(public_publication_q()).prefetch_related("attachments")


def filter_events_public(
    *,
    year: int | None = None,
    event_type: str | None = None,
    city: str | None = None,
    search: str | None = None,
) -> QuerySet[Event]:
    qs = events_public_queryset()
    if year:
        qs = qs.filter(starts_at__year=year)
    if event_type:
        qs = qs.filter(event_type=event_type)
    if city:
        qs = qs.filter(city__icontains=city.strip())
    if search:
        term = search.strip()
        if term:
            qs = qs.filter(
                Q(title__icontains=term)
                | Q(description__icontains=term)
                | Q(city__icontains=term)
            )
    return qs.order_by("starts_at", "title")


def event_by_slug_public(*, slug: str) -> Event | None:
    return events_public_queryset().filter(slug=slug).first()


def next_upcoming_event_public() -> Event | None:
    now = timezone.now()
    return (
        events_public_queryset()
        .filter(starts_at__gte=now)
        .order_by("starts_at")
        .first()
    )
