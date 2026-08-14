from django.urls import path

from apps.news.api.views import (
    ManageNewsCategoryListCreateView,
    ManageNewsDetailView,
    ManageNewsListCreateView,
    NewsCategoryListView,
    NewsDetailView,
    NewsLatestView,
    NewsListView,
)

urlpatterns = [
    path("categories/", NewsCategoryListView.as_view(), name="news-categories"),
    path("latest/", NewsLatestView.as_view(), name="news-latest"),
    path("manage/categories/", ManageNewsCategoryListCreateView.as_view(), name="news-manage-categories"),
    path("manage/articles/", ManageNewsListCreateView.as_view(), name="news-manage-list"),
    path("manage/articles/<slug:slug>/", ManageNewsDetailView.as_view(), name="news-manage-detail"),
    path("", NewsListView.as_view(), name="news-list"),
    path("<slug:slug>/", NewsDetailView.as_view(), name="news-detail"),
]
