from .base import *  # noqa: F403
from .storage import configure_railway_hosts, configure_storages

DEBUG = False

SECRET_KEY = env("DJANGO_SECRET_KEY")  # noqa: F405
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=[])  # noqa: F405
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])  # noqa: F405

configure_railway_hosts(env, settings=locals())  # noqa: F405

SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)  # noqa: F405
# Platform probes hit these over plain HTTP; a 301 would fail the healthcheck.
SECURE_REDIRECT_EXEMPT = [r"^healthz$", r"^readyz$"]
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# Static files via WhiteNoise (inserted right after SecurityMiddleware)
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")  # noqa: F405

configure_storages(env, settings=locals())  # noqa: F405

# Redis: Railway injects REDIS_URL when the Redis plugin is linked
_redis_url = env("REDIS_URL", default=None)  # noqa: F405
if _redis_url:
    CELERY_BROKER_URL = env("CELERY_BROKER_URL", default=_redis_url)  # noqa: F405
    CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", default=_redis_url)  # noqa: F405

CELERY_TASK_ALWAYS_EAGER = env.bool("CELERY_TASK_ALWAYS_EAGER", default=False)  # noqa: F405
