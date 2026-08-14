from __future__ import annotations

from django.http import Http404
from django_filters import rest_framework as filters
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cms.permissions import IsCmsEditor
from apps.news.api.serializers import (
    NewsCategorySerializer,
    NewsDetailSerializer,
    NewsListSerializer,
    NewsUpdateSerializer,
    NewsWriteSerializer,
)
from apps.news.models import NewsArticle, NewsCategory
from apps.news.selectors import (
    article_by_slug_public,
    categories_public,
    filter_articles_public,
    latest_articles_public,
)
from apps.news.services import (
    create_news_article,
    create_news_category,
    delete_news_article,
    get_client_ip,
    update_news_article,
)


class NewsFilter(filters.FilterSet):
    category = filters.CharFilter(field_name="category__slug")
    q = filters.CharFilter(method="filter_search")

    class Meta:
        model = NewsArticle
        fields = ["category"]

    def filter_search(self, queryset, name, value):
        return filter_articles_public(queryset=queryset, search=value)


class NewsCategoryListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = NewsCategorySerializer
    pagination_class = None

    def get_queryset(self):
        return categories_public()


class NewsListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = NewsListSerializer
    filterset_class = NewsFilter

    def get_queryset(self):
        return filter_articles_public(
            category_slug=self.request.query_params.get("category"),
            search=self.request.query_params.get("q"),
        )


class NewsLatestView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = NewsListSerializer
    pagination_class = None

    def get_queryset(self):
        limit = min(int(self.request.query_params.get("limit", 3)), 10)
        return latest_articles_public(limit=limit)


class NewsDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug: str):
        article = article_by_slug_public(slug=slug)
        if not article:
            raise Http404
        return Response(NewsDetailSerializer(article, context={"request": request}).data)


class ManageNewsCategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    serializer_class = NewsCategorySerializer
    pagination_class = None
    queryset = NewsCategory.objects.filter(is_active=True)

    def perform_create(self, serializer):
        category = create_news_category(
            name=serializer.validated_data["name"],
            sort_order=serializer.validated_data.get("sort_order", 0),
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )
        serializer.instance = category


class ManageNewsListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return NewsWriteSerializer
        return NewsListSerializer

    def get_queryset(self):
        return NewsArticle.objects.select_related("category").order_by("-updated_at")

    def create(self, request, *args, **kwargs):
        serializer = NewsWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        category = NewsCategory.objects.get(pk=data["category_id"])
        article = create_news_article(
            title=data["title"],
            summary=data.get("summary", ""),
            body=data.get("body", ""),
            category=category,
            author_name=data.get("author_name", ""),
            status=data.get("status"),
            published_at=data.get("published_at"),
            og_title=data.get("og_title", ""),
            og_description=data.get("og_description", ""),
            cover_image=data.get("cover_image"),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            NewsDetailSerializer(article, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManageNewsDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCmsEditor]
    lookup_field = "slug"
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return NewsArticle.objects.select_related("category")

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return NewsUpdateSerializer
        return NewsDetailSerializer

    def update(self, request, *args, **kwargs):
        article = self.get_object()
        serializer = NewsUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        cover_image = data.pop("cover_image", None)
        if "category_id" in data:
            data["category"] = NewsCategory.objects.get(pk=data.pop("category_id"))
        article = update_news_article(
            article=article,
            data=data,
            cover_image=cover_image,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(NewsDetailSerializer(article, context={"request": request}).data)

    def perform_destroy(self, instance):
        delete_news_article(
            article=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )
