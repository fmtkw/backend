"""API v1 route registry.

Each domain app exposes its public/admin routes under apps.<name>.api.urls.
"""

from django.urls import include, path

urlpatterns = [
    path("auth/", include("apps.accounts.api.urls")),
    path("cms/", include("apps.cms.api.urls")),
    path("wushu/", include("apps.wushu.api.urls")),
    path("news/", include("apps.news.api.urls")),
    path("events/", include("apps.events.api.urls")),
    path("membership/", include("apps.membership.api.urls")),
    path("billing/", include("apps.billing.api.urls")),
    path("documents/", include("apps.documents.api.urls")),
    path("ombudsman/", include("apps.ombudsman.api.urls")),
    path("files/", include("apps.files.api.urls")),
]
