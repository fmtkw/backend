from django.urls import path

from apps.documents.api.views import (
    ActiveNoticesView,
    AvailableYearsView,
    CategoryDetailView,
    CategoryListView,
    DocumentDetailView,
    DocumentDownloadView,
    DocumentListView,
    ManageCategoryDetailView,
    ManageCategoryListCreateView,
    ManageDocumentDetailView,
    ManageDocumentListCreateView,
    ManagePublicResourceListCreateView,
    PublicResourceListView,
)

urlpatterns = [
    path("categories/", CategoryListView.as_view(), name="documents-categories"),
    path("categories/<slug:slug>/", CategoryDetailView.as_view(), name="documents-category-detail"),
    path("years/", AvailableYearsView.as_view(), name="documents-years"),
    path("notices/active/", ActiveNoticesView.as_view(), name="documents-active-notices"),
    path("resources/", PublicResourceListView.as_view(), name="documents-resources"),
    path("manage/categories/", ManageCategoryListCreateView.as_view(), name="documents-manage-categories"),
    path(
        "manage/categories/<slug:slug>/",
        ManageCategoryDetailView.as_view(),
        name="documents-manage-category-detail",
    ),
    path("manage/documents/", ManageDocumentListCreateView.as_view(), name="documents-manage-list"),
    path(
        "manage/documents/<slug:slug>/",
        ManageDocumentDetailView.as_view(),
        name="documents-manage-detail",
    ),
    path(
        "manage/resources/",
        ManagePublicResourceListCreateView.as_view(),
        name="documents-manage-resources",
    ),
    path("", DocumentListView.as_view(), name="documents-list"),
    path("<slug:slug>/download/", DocumentDownloadView.as_view(), name="documents-download"),
    path("<slug:slug>/", DocumentDetailView.as_view(), name="documents-detail"),
]
