from __future__ import annotations

import uuid
from pathlib import Path

from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel
from apps.core.publishing import PublicationStatus, build_unique_slug


def page_cover_upload_to(instance, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    return f"cms/pages/{uuid.uuid4().hex}{extension}"


def board_photo_upload_to(instance, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    return f"cms/board/{uuid.uuid4().hex}{extension}"


class Page(SoftDeleteModel):
    """Páginas institucionais editáveis (RF-02, RF-07, etc.)."""

    title = models.CharField("título", max_length=255)
    slug = models.SlugField("slug", max_length=120, unique=True)
    summary = models.TextField("resumo", blank=True)
    body = models.TextField("conteúdo", blank=True)
    cover_image = models.ImageField("imagem de capa", upload_to=page_cover_upload_to, blank=True)
    status = models.CharField(
        max_length=16,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
        db_index=True,
    )
    published_at = models.DateTimeField(default=timezone.now, db_index=True)
    og_title = models.CharField(max_length=255, blank=True)
    og_description = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["slug"]
        verbose_name = "página institucional"
        verbose_name_plural = "páginas institucionais"

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = build_unique_slug(Page, self.title)
        super().save(*args, **kwargs)


class BoardMember(SoftDeleteModel):
    name = models.CharField("nome", max_length=120)
    role = models.CharField("cargo", max_length=120)
    photo = models.ImageField("foto", upload_to=board_photo_upload_to, blank=True)
    mandate_start = models.DateField("início do mandato")
    mandate_end = models.DateField("fim do mandato")
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "membro da diretoria"
        verbose_name_plural = "membros da diretoria"

    def __str__(self) -> str:
        return f"{self.name} — {self.role}"


class FaqTheme(SoftDeleteModel):
    title = models.CharField("tema", max_length=120)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "tema de FAQ"
        verbose_name_plural = "temas de FAQ"

    def __str__(self) -> str:
        return self.title


class FaqItem(SoftDeleteModel):
    theme = models.ForeignKey(FaqTheme, on_delete=models.CASCADE, related_name="items")
    question = models.CharField("pergunta", max_length=255)
    answer = models.TextField("resposta")
    sort_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "question"]
        verbose_name = "pergunta frequente"
        verbose_name_plural = "perguntas frequentes"

    def __str__(self) -> str:
        return self.question
