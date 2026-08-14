from django.urls import path

from apps.cms.api.views import (
    BoardMemberListView,
    FaqListView,
    ManageBoardMemberDetailView,
    ManageBoardMemberListCreateView,
    ManageFaqItemDetailView,
    ManageFaqItemListCreateView,
    ManageFaqThemeDetailView,
    ManageFaqThemeListCreateView,
    ManagePageDetailView,
    ManagePageListCreateView,
    PageDetailView,
)

urlpatterns = [
    path("pages/<slug:slug>/", PageDetailView.as_view(), name="cms-page-detail"),
    path("organization/board/", BoardMemberListView.as_view(), name="cms-board-list"),
    path("faq/", FaqListView.as_view(), name="cms-faq-list"),
    path("manage/pages/", ManagePageListCreateView.as_view(), name="cms-manage-pages"),
    path("manage/pages/<slug:slug>/", ManagePageDetailView.as_view(), name="cms-manage-page-detail"),
    path(
        "manage/board-members/",
        ManageBoardMemberListCreateView.as_view(),
        name="cms-manage-board-list",
    ),
    path(
        "manage/board-members/<int:pk>/",
        ManageBoardMemberDetailView.as_view(),
        name="cms-manage-board-detail",
    ),
    path("manage/faq/themes/", ManageFaqThemeListCreateView.as_view(), name="cms-manage-faq-themes"),
    path(
        "manage/faq/themes/<int:pk>/",
        ManageFaqThemeDetailView.as_view(),
        name="cms-manage-faq-theme-detail",
    ),
    path("manage/faq/items/", ManageFaqItemListCreateView.as_view(), name="cms-manage-faq-items"),
    path(
        "manage/faq/items/<int:pk>/",
        ManageFaqItemDetailView.as_view(),
        name="cms-manage-faq-item-detail",
    ),
]
