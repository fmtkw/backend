from __future__ import annotations

from django.db.models import Prefetch, QuerySet

from apps.cms.models import BoardMember, FaqItem, FaqTheme, Page
from apps.core.publishing import public_publication_q


def pages_public_queryset() -> QuerySet[Page]:
    return Page.objects.filter(public_publication_q())


def page_by_slug_public(*, slug: str) -> Page | None:
    return pages_public_queryset().filter(slug=slug).first()


def board_members_public() -> QuerySet[BoardMember]:
    return BoardMember.objects.filter(is_active=True).order_by("sort_order", "name")


def faq_themes_public() -> QuerySet[FaqTheme]:
    published_items = FaqItem.objects.filter(is_published=True).order_by("sort_order", "question")
    return (
        FaqTheme.objects.filter(is_active=True)
        .prefetch_related(Prefetch("items", queryset=published_items))
        .order_by("sort_order", "title")
    )
