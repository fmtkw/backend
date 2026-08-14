from __future__ import annotations

from typing import Any

from django.db import transaction

from apps.audit.services import record_audit
from apps.core.publishing import PublicationStatus, build_unique_slug, sanitize_rich_html
from apps.news.models import NewsArticle, NewsCategory


def get_client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


@transaction.atomic
def create_news_category(*, name: str, sort_order: int = 0, actor=None, ip_address: str | None = None):
    category = NewsCategory.objects.create(
        name=name.strip(),
        slug=build_unique_slug(NewsCategory, name),
        sort_order=sort_order,
    )
    record_audit(
        action="news_category.create",
        actor=actor,
        object_type="NewsCategory",
        object_id=category.pk,
        message=f"Categoria criada: {category.name}",
        ip_address=ip_address,
    )
    return category


@transaction.atomic
def create_news_article(
    *,
    title: str,
    summary: str,
    body: str,
    category: NewsCategory,
    author_name: str = "",
    status: str = PublicationStatus.DRAFT,
    published_at=None,
    og_title: str = "",
    og_description: str = "",
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> NewsArticle:
    article = NewsArticle.objects.create(
        title=title.strip(),
        summary=summary.strip(),
        body=sanitize_rich_html(body),
        category=category,
        author_name=author_name.strip() or getattr(actor, "name", ""),
        status=status,
        published_at=published_at,
        og_title=og_title.strip(),
        og_description=og_description.strip(),
        cover_image=cover_image,
    )
    record_audit(
        action="news_article.create",
        actor=actor,
        object_type="NewsArticle",
        object_id=article.pk,
        message=f"Notícia criada: {article.title}",
        ip_address=ip_address,
    )
    return article


@transaction.atomic
def update_news_article(
    *,
    article: NewsArticle,
    data: dict[str, Any],
    cover_image=None,
    actor=None,
    ip_address: str | None = None,
) -> NewsArticle:
    if "title" in data and data["title"]:
        article.title = data["title"].strip()
        article.slug = build_unique_slug(NewsArticle, article.title, exclude_pk=article.pk)
    if "summary" in data:
        article.summary = data["summary"].strip()
    if "body" in data:
        article.body = sanitize_rich_html(data["body"])
    if "category" in data and data["category"]:
        article.category = data["category"]
    if "author_name" in data:
        article.author_name = data["author_name"].strip()
    if "status" in data and data["status"]:
        article.status = data["status"]
    if "published_at" in data and data["published_at"] is not None:
        article.published_at = data["published_at"]
    if "og_title" in data:
        article.og_title = data["og_title"].strip()
    if "og_description" in data:
        article.og_description = data["og_description"].strip()
    if cover_image is not None:
        article.cover_image = cover_image
    article.save()
    record_audit(
        action="news_article.update",
        actor=actor,
        object_type="NewsArticle",
        object_id=article.pk,
        message=f"Notícia atualizada: {article.title}",
        ip_address=ip_address,
    )
    return article


@transaction.atomic
def delete_news_article(*, article: NewsArticle, actor=None, ip_address: str | None = None) -> None:
    article.delete()
    record_audit(
        action="news_article.delete",
        actor=actor,
        object_type="NewsArticle",
        object_id=article.pk,
        message=f"Notícia removida: {article.title}",
        ip_address=ip_address,
    )
