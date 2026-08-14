from __future__ import annotations

import io
import logging

from django.db.models import Q, QuerySet

from apps.documents.models import Document, DocumentCategory, PublicResource

logger = logging.getLogger(__name__)


def categories_public(*, include_empty: bool = False) -> QuerySet[DocumentCategory]:
    queryset = DocumentCategory.objects.filter(is_active=True)
    if not include_empty:
        queryset = queryset.filter(documents__status=Document.Status.PUBLISHED).distinct()
    return queryset.order_by("sort_order", "name")


def category_by_slug(*, slug: str) -> DocumentCategory | None:
    return DocumentCategory.objects.filter(slug=slug, is_active=True).first()


def documents_public_queryset() -> QuerySet[Document]:
    return Document.objects.filter(status=Document.Status.PUBLISHED).select_related("category")


def filter_documents_public(
    *,
    queryset: QuerySet[Document] | None = None,
    category_slug: str | None = None,
    reference_year: int | None = None,
    search: str | None = None,
    ordering: str | None = None,
) -> QuerySet[Document]:
    qs = queryset if queryset is not None else documents_public_queryset()

    if category_slug:
        qs = qs.filter(category__slug=category_slug, category__is_active=True)

    if reference_year:
        qs = qs.filter(reference_year=reference_year)

    if search:
        term = search.strip()
        if term:
            qs = qs.filter(Q(title__icontains=term) | Q(description__icontains=term))

    allowed_ordering = {
        "published_at",
        "-published_at",
        "reference_year",
        "-reference_year",
        "title",
        "-title",
        "sort_order",
        "-sort_order",
    }
    if ordering in allowed_ordering:
        return qs.order_by(ordering, "-published_at")
    return qs.order_by("-published_at", "sort_order", "title")


def document_by_slug_public(*, slug: str) -> Document | None:
    return documents_public_queryset().filter(slug=slug).first()


def available_years_public(*, category_slug: str | None = None) -> list[int]:
    qs = documents_public_queryset()
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    return list(qs.values_list("reference_year", flat=True).distinct().order_by("-reference_year"))


def active_notices_public() -> QuerySet[Document]:
    from django.utils import timezone

    today = timezone.localdate()
    return (
        documents_public_queryset()
        .filter(category__slug="editais", valid_until__gte=today)
        .order_by("valid_until", "-published_at")
    )


def public_resources_public() -> QuerySet[PublicResource]:
    return (
        PublicResource.objects.filter(status=PublicResource.Status.PUBLISHED)
        .prefetch_related("documents")
        .order_by("-reference_year", "-published_at")
    )


def detect_likely_scanned_pdf(*, file_content: bytes) -> bool:
    """Return True when a PDF has little or no extractable text."""
    try:
        from pypdf import PdfReader
    except ImportError:
        logger.warning("pypdf not installed; skipping scanned PDF detection")
        return False

    if not file_content.startswith(b"%PDF"):
        return False

    try:
        reader = PdfReader(io.BytesIO(file_content))
        text_chunks: list[str] = []
        for page in reader.pages[:5]:
            text_chunks.append(page.extract_text() or "")
        extracted = "".join(text_chunks).strip()
        return len(extracted) < 40
    except Exception:
        logger.exception("Failed to inspect PDF for searchable text")
        return False
