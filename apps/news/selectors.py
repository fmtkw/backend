from __future__ import annotations

from django.db.models import Q, QuerySet

from apps.core.publishing import public_publication_q
from apps.news.models import NewsArticle, NewsCategory


def categories_public() -> QuerySet[NewsCategory]:
    return NewsCategory.objects.filter(is_active=True).order_by("sort_order", "name")


def articles_public_queryset() -> QuerySet[NewsArticle]:
    return NewsArticle.objects.filter(public_publication_q()).select_related("category")


def filter_articles_public(
    *,
    queryset: QuerySet[NewsArticle] | None = None,
    category_slug: str | None = None,
    search: str | None = None,
) -> QuerySet[NewsArticle]:
    qs = queryset if queryset is not None else articles_public_queryset()
    if category_slug:
        qs = qs.filter(category__slug=category_slug, category__is_active=True)
    if search:
        term = search.strip()
        if term:
            qs = qs.filter(Q(title__icontains=term) | Q(summary__icontains=term))
    return qs.order_by("-published_at", "title")


def article_by_slug_public(*, slug: str) -> NewsArticle | None:
    return articles_public_queryset().filter(slug=slug).first()


def latest_articles_public(*, limit: int = 3) -> QuerySet[NewsArticle]:
    return articles_public_queryset().order_by("-published_at")[:limit]
