from __future__ import annotations

import uuid
from pathlib import Path

from django.db import models
from django.utils import timezone

from apps.core.models import SoftDeleteModel
from apps.core.publishing import PublicationStatus, build_unique_slug


def event_cover_upload_to(instance, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    return f"events/covers/{uuid.uuid4().hex}{extension}"


def event_attachment_upload_to(instance: EventAttachment, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    return f"events/attachments/{uuid.uuid4().hex}{extension}"


class Event(SoftDeleteModel):
    class EventType(models.TextChoices):
        CHAMPIONSHIP = "campeonato", "Campeonato"
        COURSE = "curso", "Curso"
        SEMINAR = "seminario", "Seminário"
        BELT_EXAM = "exame_faixa", "Exame de faixa"
        ASSEMBLY = "assembleia", "Assembleia"
        TECHNICAL_CONGRESS = "congresso_tecnico", "Congresso técnico"

    class EventStatus(models.TextChoices):
        CONFIRMED = "confirmado", "Confirmado"
        TBD = "a_confirmar", "A confirmar"
        CLOSED = "encerrado", "Encerrado"
        CANCELLED = "cancelado", "Cancelado"

    title = models.CharField("título", max_length=255)
    slug = models.SlugField("slug", max_length=255, unique=True)
    event_type = models.CharField("tipo", max_length=32, choices=EventType.choices, db_index=True)
    starts_at = models.DateTimeField("início", db_index=True)
    ends_at = models.DateTimeField("fim")
    city = models.CharField("cidade", max_length=120, db_index=True)
    address = models.CharField("endereço", max_length=255, blank=True)
    description = models.TextField("descrição", blank=True)
    cover_image = models.ImageField("imagem", upload_to=event_cover_upload_to, blank=True)
    event_status = models.CharField(
        "situação do evento",
        max_length=16,
        choices=EventStatus.choices,
        default=EventStatus.CONFIRMED,
        db_index=True,
    )
    status_override = models.BooleanField(
        "situação manual",
        default=False,
        help_text="Quando marcado, não altera automaticamente para encerrado.",
    )
    post_event_content = models.TextField("conteúdo pós-evento", blank=True)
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
        ordering = ["starts_at", "title"]
        verbose_name = "evento"
        verbose_name_plural = "eventos"

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = build_unique_slug(Event, self.title)
        super().save(*args, **kwargs)

    @property
    def resolved_event_status(self) -> str:
        if self.status_override:
            return self.event_status
        if self.ends_at < timezone.now() and self.event_status not in {
            self.EventStatus.CANCELLED,
            self.EventStatus.CLOSED,
        }:
            return self.EventStatus.CLOSED
        return self.event_status


class EventAttachment(SoftDeleteModel):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="attachments")
    label = models.CharField("rótulo", max_length=120)
    file = models.FileField(upload_to=event_attachment_upload_to)
    original_filename = models.CharField(max_length=255, blank=True)
    file_size = models.PositiveBigIntegerField(default=0)
    content_type = models.CharField(max_length=128, blank=True)

    class Meta:
        ordering = ["label"]

    def __str__(self) -> str:
        return self.label
