from __future__ import annotations

from typing import Any

from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.audit.services import record_audit
from apps.core.exceptions import ApplicationError
from apps.documents.models import Document, DocumentCategory, PublicResource
from apps.documents.selectors import detect_likely_scanned_pdf
from apps.documents.validators import validate_document_upload


def _unique_category_slug(name: str, *, exclude_pk: int | None = None) -> str:
    base = slugify(name) or "categoria"
    slug = base
    counter = 2
    queryset = DocumentCategory.all_objects.filter(slug=slug)
    if exclude_pk:
        queryset = queryset.exclude(pk=exclude_pk)
    while queryset.exists():
        slug = f"{base}-{counter}"
        counter += 1
        queryset = DocumentCategory.all_objects.filter(slug=slug)
        if exclude_pk:
            queryset = queryset.exclude(pk=exclude_pk)
    return slug


@transaction.atomic
def create_category(
    *,
    name: str,
    description: str = "",
    sort_order: int = 0,
    actor=None,
    ip_address: str | None = None,
) -> DocumentCategory:
    category = DocumentCategory.objects.create(
        name=name.strip(),
        slug=_unique_category_slug(name),
        description=description.strip(),
        is_default=False,
        sort_order=sort_order,
        is_active=True,
    )
    record_audit(
        action="document_category.create",
        actor=actor,
        object_type="DocumentCategory",
        object_id=category.pk,
        message=f"Categoria criada: {category.name}",
        ip_address=ip_address,
    )
    return category


@transaction.atomic
def update_category(
    *,
    category: DocumentCategory,
    data: dict[str, Any],
    actor=None,
    ip_address: str | None = None,
) -> DocumentCategory:
    if "name" in data and data["name"]:
        category.name = data["name"].strip()
    if "description" in data:
        category.description = data["description"].strip()
    if "sort_order" in data and data["sort_order"] is not None:
        category.sort_order = data["sort_order"]
    if "is_active" in data and data["is_active"] is not None:
        category.is_active = data["is_active"]
    category.save()
    record_audit(
        action="document_category.update",
        actor=actor,
        object_type="DocumentCategory",
        object_id=category.pk,
        message=f"Categoria atualizada: {category.name}",
        ip_address=ip_address,
    )
    return category


def _read_uploaded_file(uploaded_file) -> tuple[bytes, str, int]:
    content = uploaded_file.read()
    uploaded_file.seek(0)
    content_type = getattr(uploaded_file, "content_type", "") or "application/octet-stream"
    size = getattr(uploaded_file, "size", len(content))
    validate_document_upload(size=size, content_type=content_type)
    return content, content_type, size


@transaction.atomic
def create_document(
    *,
    title: str,
    reference_year: int,
    category: DocumentCategory,
    description: str = "",
    uploaded_file,
    published_at=None,
    valid_until=None,
    sort_order: int = 0,
    status: str = Document.Status.DRAFT,
    actor=None,
    ip_address: str | None = None,
) -> Document:
    content, content_type, size = _read_uploaded_file(uploaded_file)
    is_scanned = False
    if content_type == "application/pdf":
        is_scanned = detect_likely_scanned_pdf(file_content=content)

    document = Document(
        title=title.strip(),
        reference_year=reference_year,
        category=category,
        description=description.strip(),
        original_filename=getattr(uploaded_file, "name", "") or "arquivo",
        file_size=size,
        content_type=content_type,
        is_likely_scanned=is_scanned,
        published_at=published_at or timezone.now(),
        valid_until=valid_until,
        sort_order=sort_order,
        status=status,
    )
    document.file = uploaded_file
    document.save()

    record_audit(
        action="document.create",
        actor=actor,
        object_type="Document",
        object_id=document.pk,
        message=f"Documento criado: {document.title}",
        payload={"status": document.status, "category": category.slug},
        ip_address=ip_address,
    )
    return document


@transaction.atomic
def update_document(
    *,
    document: Document,
    data: dict[str, Any],
    uploaded_file=None,
    actor=None,
    ip_address: str | None = None,
) -> Document:
    if "title" in data and data["title"]:
        document.title = data["title"].strip()
        document.slug = Document._build_unique_slug(document.title, exclude_pk=document.pk)
    if "reference_year" in data and data["reference_year"] is not None:
        document.reference_year = data["reference_year"]
    if "description" in data:
        document.description = data["description"].strip()
    if "category" in data and data["category"] is not None:
        document.category = data["category"]
    if "published_at" in data and data["published_at"] is not None:
        document.published_at = data["published_at"]
    if "valid_until" in data:
        document.valid_until = data["valid_until"]
    if "sort_order" in data and data["sort_order"] is not None:
        document.sort_order = data["sort_order"]
    if "status" in data and data["status"]:
        document.status = data["status"]

    if uploaded_file is not None:
        content, content_type, size = _read_uploaded_file(uploaded_file)
        document.original_filename = getattr(uploaded_file, "name", "") or document.original_filename
        document.file_size = size
        document.content_type = content_type
        document.is_likely_scanned = (
            detect_likely_scanned_pdf(file_content=content)
            if content_type == "application/pdf"
            else False
        )
        document.file = uploaded_file

    document.save()
    record_audit(
        action="document.update",
        actor=actor,
        object_type="Document",
        object_id=document.pk,
        message=f"Documento atualizado: {document.title}",
        payload={"status": document.status},
        ip_address=ip_address,
    )
    return document


@transaction.atomic
def delete_document(*, document: Document, actor=None, ip_address: str | None = None) -> None:
    document.delete()
    record_audit(
        action="document.delete",
        actor=actor,
        object_type="Document",
        object_id=document.pk,
        message=f"Documento removido: {document.title}",
        ip_address=ip_address,
    )


@transaction.atomic
def create_public_resource(
    *,
    title: str,
    reference_year: int,
    amount,
    origin: str,
    purpose: str,
    document_ids: list[int] | None = None,
    status: str = PublicResource.Status.DRAFT,
    actor=None,
    ip_address: str | None = None,
) -> PublicResource:
    resource = PublicResource.objects.create(
        title=title.strip(),
        reference_year=reference_year,
        amount=amount,
        origin=origin.strip(),
        purpose=purpose.strip(),
        status=status,
    )
    if document_ids:
        docs = Document.objects.filter(pk__in=document_ids)
        resource.documents.set(docs)
    record_audit(
        action="public_resource.create",
        actor=actor,
        object_type="PublicResource",
        object_id=resource.pk,
        message=f"Recurso público criado: {resource.title}",
        ip_address=ip_address,
    )
    return resource


def get_client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")
