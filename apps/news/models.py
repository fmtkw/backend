from __future__ import annotations

import uuid
from pathlib import Path

from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel
from apps.core.publishing import PublicationStatus, build_unique_slug


def news_cover_upload_to(instance, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    return f"news/covers/{uuid.uuid4().hex}{extension}"


class NewsCategory(SoftDeleteModel):
    name = models.CharField("nome", max_length=120)
    slug = models.SlugField("slug", max_length=120, unique=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "categoria de notícia"
        verbose_name_plural = "categorias de notícia"

    def __str__(self) -> str:
        return self.name


class NewsArticle(SoftDeleteModel):
    title = models.CharField("título", max_length=255)
    slug = models.SlugField("slug", max_length=255, unique=True)
    summary = models.TextField("resumo", blank=True)
    body = models.TextField("corpo", blank=True)
    cover_image = models.ImageField("imagem de capa", upload_to=news_cover_upload_to, blank=True)
    author_name = models.CharField("autor", max_length=120, blank=True)
    category = models.ForeignKey(
        NewsCategory,
        on_delete=models.PROTECT,
        related_name="articles",
        verbose_name="categoria",
    )
    status = models.CharField(
        max_length=16,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
        db_index=True,
    )
    published_at = models.DateTimeField("publicação", default=timezone.now, db_index=True)
    og_title = models.CharField("Open Graph — título", max_length=255, blank=True)
    og_description = models.CharField("Open Graph — descrição", max_length=300, blank=True)

    class Meta:
        ordering = ["-published_at", "title"]
        verbose_name = "notícia"
        verbose_name_plural = "notícias"
        indexes = [models.Index(fields=["status", "-published_at"])]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = build_unique_slug(NewsArticle, self.title)
        if not self.author_name and hasattr(self, "_actor_name"):
            self.author_name = self._actor_name
        super().save(*args, **kwargs)

    @property
    def og_title_resolved(self) -> str:
        return self.og_title or self.title

    @property
    def og_description_resolved(self) -> str:
        return self.og_description or self.summary
