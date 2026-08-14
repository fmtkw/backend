from __future__ import annotations

from apps.files.validators import (
    ALLOWED_DOCUMENT_CONTENT_TYPES,
    DEFAULT_MAX_BYTES,
    validate_content_type,
    validate_upload_size,
)


def validate_document_upload(*, size: int, content_type: str) -> None:
    validate_upload_size(size, max_bytes=DEFAULT_MAX_BYTES)
    validate_content_type(content_type, allowed=ALLOWED_DOCUMENT_CONTENT_TYPES)
