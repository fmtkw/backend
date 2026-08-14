from __future__ import annotations


def absolute_media_url(request, file_field) -> str | None:
    if not file_field:
        return None
    if request:
        return request.build_absolute_uri(file_field.url)
    return file_field.url
