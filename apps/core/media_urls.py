from __future__ import annotations


def absolute_media_url(request, file_field) -> str | None:
    if not file_field:
        return None
    url = file_field.url
    if url.startswith(("http://", "https://")):
        return url
    if request:
        return request.build_absolute_uri(url)
    return url
