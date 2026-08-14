from django.urls import path

from apps.wushu.api.views import (
    ManageModalityDetailView,
    ManageModalityListCreateView,
    ModalityDetailView,
    ModalityListView,
)

urlpatterns = [
    path("manage/modalities/", ManageModalityListCreateView.as_view(), name="wushu-manage-list"),
    path(
        "manage/modalities/<slug:slug>/",
        ManageModalityDetailView.as_view(),
        name="wushu-manage-detail",
    ),
    path("", ModalityListView.as_view(), name="wushu-list"),
    path("<slug:slug>/", ModalityDetailView.as_view(), name="wushu-detail"),
]
