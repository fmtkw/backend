"""Production storage: WhiteNoise (static) + optional S3/R2 (media)."""

from __future__ import annotations

import os
from typing import Any


def _get(settings: dict[str, Any], key: str, default: Any = None) -> Any:
    return settings.get(key, default)


def _set(settings: dict[str, Any], key: str, value: Any) -> None:
    settings[key] = value


def _append_unique(hosts: list[str], value: str) -> None:
    if value not in hosts:
        hosts.append(value)


def configure_railway_hosts(env, *, settings: dict[str, Any]) -> None:
    """Append Railway healthcheck/public domains to ALLOWED_HOSTS."""
    allowed_hosts = _get(settings, "ALLOWED_HOSTS", [])

    # Railway healthchecks send Host: healthcheck.railway.app (see Railway docs).
    for host in (
        "healthcheck.railway.app",
        "localhost",
        "127.0.0.1",
        ".up.railway.app",
    ):
        _append_unique(allowed_hosts, host)

    railway_domain = os.environ.get("RAILWAY_PUBLIC_DOMAIN")
    if railway_domain:
        _append_unique(allowed_hosts, railway_domain)

        trusted_origins = _get(settings, "CSRF_TRUSTED_ORIGINS", [])
        trusted = f"https://{railway_domain}"
        if trusted not in trusted_origins:
            trusted_origins.append(trusted)


def configure_storages(env, *, settings: dict[str, Any]) -> None:
    """Configure static (WhiteNoise) and media (filesystem or S3-compatible) backends."""
    use_s3 = env.bool("USE_S3_MEDIA", default=False)

    staticfiles_backend = "whitenoise.storage.CompressedStaticFilesStorage"

    if use_s3:
        bucket = env("AWS_STORAGE_BUCKET_NAME")
        options = {
            "bucket_name": bucket,
            "access_key": env("AWS_ACCESS_KEY_ID"),
            "secret_key": env("AWS_SECRET_ACCESS_KEY"),
            "region_name": env("AWS_S3_REGION_NAME", default="auto"),
            "default_acl": None,
            "querystring_auth": False,
            "file_overwrite": False,
        }
        endpoint = env("AWS_S3_ENDPOINT_URL", default=None)
        if endpoint:
            options["endpoint_url"] = endpoint
        custom_domain = env("AWS_S3_CUSTOM_DOMAIN", default=None)
        if custom_domain:
            options["custom_domain"] = custom_domain

        _set(
            settings,
            "STORAGES",
            {
                "default": {
                    "BACKEND": "storages.backends.s3.S3Storage",
                    "OPTIONS": options,
                },
                "staticfiles": {
                    "BACKEND": staticfiles_backend,
                },
            },
        )
        _set(settings, "SERVE_LOCAL_MEDIA", False)
        return

    media_root = env("MEDIA_ROOT", default=str(_get(settings, "MEDIA_ROOT")))
    _set(settings, "MEDIA_ROOT", media_root)

    # No OPTIONS: FileSystemStorage then reads MEDIA_ROOT/MEDIA_URL from settings,
    # where Django has already normalised MEDIA_URL to a leading slash.
    _set(
        settings,
        "STORAGES",
        {
            "default": {
                "BACKEND": "django.core.files.storage.FileSystemStorage",
            },
            "staticfiles": {
                "BACKEND": staticfiles_backend,
            },
        },
    )
    _set(settings, "SERVE_LOCAL_MEDIA", env.bool("SERVE_LOCAL_MEDIA", default=True))
