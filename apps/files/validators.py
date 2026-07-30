"""Upload validation helpers (RNF-20). Domain services call these before persisting."""

from __future__ import annotations

ALLOWED_IMAGE_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}

ALLOWED_DOCUMENT_CONTENT_TYPES = {
    "application/pdf",
    *ALLOWED_IMAGE_CONTENT_TYPES,
}

DEFAULT_MAX_BYTES = 10 * 1024 * 1024


def validate_upload_size(size: int, *, max_bytes: int = DEFAULT_MAX_BYTES) -> None:
    from apps.core.exceptions import ApplicationError

    if size > max_bytes:
        raise ApplicationError(
            f"Arquivo excede o tamanho máximo de {max_bytes // (1024 * 1024)} MB.",
            code="file_too_large",
        )


def validate_content_type(content_type: str, *, allowed: set[str]) -> None:
    from apps.core.exceptions import ApplicationError

    if content_type not in allowed:
        raise ApplicationError(
            "Tipo de arquivo não permitido.",
            code="file_type_not_allowed",
        )
