from __future__ import annotations

import uuid
from pathlib import Path

from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from apps.core.models import SoftDeleteModel


def document_upload_to(instance: Document, filename: str) -> str:
    extension = Path(filename).suffix.lower()
    return f"documents/{instance.reference_year}/{uuid.uuid4().hex}{extension}"


class DocumentCategory(SoftDeleteModel):
    name = models.CharField("nome", max_length=120)
    slug = models.SlugField("slug", max_length=120, unique=True)
    description = models.TextField("descrição", blank=True)
    is_default = models.BooleanField(
        "categoria padrão",
        default=False,
        help_text="Categorias fixas do MVP (RF-57).",
    )
    sort_order = models.PositiveIntegerField("ordem", default=0)
    is_active = models.BooleanField("ativa", default=True, db_index=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "categoria de documento"
        verbose_name_plural = "categorias de documento"

    def __str__(self) -> str:
        return self.name


class Document(SoftDeleteModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Rascunho"
        PUBLISHED = "published", "Publicado"

    title = models.CharField("título", max_length=255)
    slug = models.SlugField("slug", max_length=255, unique=True)
    reference_year = models.PositiveIntegerField("ano de referência", db_index=True)
    published_at = models.DateTimeField("data de publicação", default=timezone.now, db_index=True)
    category = models.ForeignKey(
        DocumentCategory,
        on_delete=models.PROTECT,
        related_name="documents",
        verbose_name="categoria",
    )
    description = models.TextField("descrição", blank=True)
    file = models.FileField("arquivo", upload_to=document_upload_to)
    original_filename = models.CharField("nome original", max_length=255, blank=True)
    file_size = models.PositiveBigIntegerField("tamanho (bytes)", default=0)
    content_type = models.CharField("tipo MIME", max_length=128, blank=True)
    is_likely_scanned = models.BooleanField(
        "provável PDF escaneado",
        default=False,
        help_text="Alerta quando o PDF não tem texto pesquisável (RF-58).",
    )
    status = models.CharField(
        "situação",
        max_length=16,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    valid_until = models.DateField(
        "vigência até",
        null=True,
        blank=True,
        help_text="Usado em editais e convocações (RF-63).",
    )
    sort_order = models.PositiveIntegerField(
        "ordem",
        default=0,
        help_text="Ordem cronológica em atas e calendários (RF-60).",
    )

    class Meta:
        ordering = ["-published_at", "sort_order", "title"]
        verbose_name = "documento"
        verbose_name_plural = "documentos"
        indexes = [
            models.Index(fields=["status", "reference_year"]),
            models.Index(fields=["category", "status", "-published_at"]),
        ]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._build_unique_slug(self.title)
        super().save(*args, **kwargs)

    @classmethod
    def _build_unique_slug(cls, title: str, *, exclude_pk: int | None = None) -> str:
        base = slugify(title) or "documento"
        slug = base
        counter = 2
        queryset = cls.all_objects.filter(slug=slug)
        if exclude_pk:
            queryset = queryset.exclude(pk=exclude_pk)
        while queryset.exists():
            slug = f"{base}-{counter}"
            counter += 1
            queryset = cls.all_objects.filter(slug=slug)
            if exclude_pk:
                queryset = queryset.exclude(pk=exclude_pk)
        return slug

    @property
    def is_highlight_active(self) -> bool:
        if self.status != self.Status.PUBLISHED:
            return False
        if self.valid_until is None:
            return False
        return self.valid_until >= timezone.localdate()


class PublicResource(SoftDeleteModel):
    """Recursos públicos com prestação de contas vinculada (RF-61)."""

    class Status(models.TextChoices):
        DRAFT = "draft", "Rascunho"
        PUBLISHED = "published", "Publicado"

    title = models.CharField("título", max_length=255)
    slug = models.SlugField("slug", max_length=255, unique=True)
    reference_year = models.PositiveIntegerField("ano de referência", db_index=True)
    published_at = models.DateTimeField("data de publicação", default=timezone.now)
    amount = models.DecimalField("valor (R$)", max_digits=14, decimal_places=2)
    origin = models.CharField("origem", max_length=255)
    purpose = models.TextField("finalidade")
    status = models.CharField(
        "situação",
        max_length=16,
        choices=Status.choices,
        default=Status.DRAFT,
        db_index=True,
    )
    documents = models.ManyToManyField(
        Document,
        blank=True,
        related_name="public_resources",
        verbose_name="documentos vinculados",
    )

    class Meta:
        ordering = ["-reference_year", "-published_at", "title"]
        verbose_name = "recurso público"
        verbose_name_plural = "recursos públicos"

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = Document._build_unique_slug(self.title)
        super().save(*args, **kwargs)
