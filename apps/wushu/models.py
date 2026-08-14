from __future__ import annotations

import uuid
from pathlib import Path

from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel
from apps.core.publishing import PublicationStatus, build_unique_slug


def modality_cover_upload_to(instance, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    return f"wushu/modalities/{uuid.uuid4().hex}{extension}"


class Modality(SoftDeleteModel):
    title = models.CharField("título", max_length=120)
    slug = models.SlugField("slug", max_length=120, unique=True)
    summary = models.TextField("resumo", blank=True)
    body = models.TextField("descrição", blank=True)
    cover_image = models.ImageField("imagem", upload_to=modality_cover_upload_to, blank=True)
    video_url = models.URLField("vídeo incorporado", blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=16,
        choices=PublicationStatus.choices,
        default=PublicationStatus.DRAFT,
        db_index=True,
    )
    published_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "modalidade"
        verbose_name_plural = "modalidades"

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = build_unique_slug(Modality, self.title)
        super().save(*args, **kwargs)
