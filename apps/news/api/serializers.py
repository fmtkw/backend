from __future__ import annotations

from rest_framework import serializers

from apps.core.media_urls import absolute_media_url
from apps.news.models import NewsArticle, NewsCategory


class NewsCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsCategory
        fields = ["id", "name", "slug", "sort_order"]


class NewsListSerializer(serializers.ModelSerializer):
    category = NewsCategorySerializer(read_only=True)
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = NewsArticle
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "author_name",
            "published_at",
            "status",
            "category",
            "cover_url",
            "og_title",
            "og_description",
        ]

    def get_cover_url(self, obj: NewsArticle) -> str | None:
        return absolute_media_url(self.context.get("request"), obj.cover_image)


class NewsDetailSerializer(NewsListSerializer):
    class Meta(NewsListSerializer.Meta):
        fields = NewsListSerializer.Meta.fields + ["body"]


class NewsWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    summary = serializers.CharField(required=False, allow_blank=True, default="")
    body = serializers.CharField(required=False, allow_blank=True, default="")
    category_id = serializers.IntegerField()
    author_name = serializers.CharField(required=False, allow_blank=True, default="")
    status = serializers.ChoiceField(choices=NewsArticle._meta.get_field("status").choices)
    published_at = serializers.DateTimeField(required=False)
    og_title = serializers.CharField(required=False, allow_blank=True, default="")
    og_description = serializers.CharField(required=False, allow_blank=True, default="")
    cover_image = serializers.ImageField(required=False)

    def validate_category_id(self, value: int) -> int:
        if not NewsCategory.objects.filter(pk=value, is_active=True).exists():
            raise serializers.ValidationError("Categoria inválida.")
        return value


class NewsUpdateSerializer(NewsWriteSerializer):
    title = serializers.CharField(max_length=255, required=False)
    category_id = serializers.IntegerField(required=False)
    status = serializers.ChoiceField(choices=NewsArticle._meta.get_field("status").choices, required=False)
