from __future__ import annotations

from rest_framework import serializers

from apps.cms.models import BoardMember, FaqItem, FaqTheme, Page
from apps.core.media_urls import absolute_media_url


class PageListSerializer(serializers.ModelSerializer):
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = Page
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "status",
            "published_at",
            "cover_url",
            "og_title",
            "og_description",
        ]

    def get_cover_url(self, obj: Page) -> str | None:
        return absolute_media_url(self.context.get("request"), obj.cover_image)


class PageDetailSerializer(PageListSerializer):
    class Meta(PageListSerializer.Meta):
        fields = PageListSerializer.Meta.fields + ["body"]


class PageWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    summary = serializers.CharField(required=False, allow_blank=True, default="")
    body = serializers.CharField(required=False, allow_blank=True, default="")
    status = serializers.ChoiceField(choices=Page._meta.get_field("status").choices)
    published_at = serializers.DateTimeField(required=False)
    og_title = serializers.CharField(required=False, allow_blank=True, default="")
    og_description = serializers.CharField(required=False, allow_blank=True, default="")
    cover_image = serializers.ImageField(required=False)


class PageUpdateSerializer(PageWriteSerializer):
    title = serializers.CharField(max_length=255, required=False)
    status = serializers.ChoiceField(choices=Page._meta.get_field("status").choices, required=False)


class BoardMemberSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = BoardMember
        fields = [
            "id",
            "name",
            "role",
            "photo_url",
            "mandate_start",
            "mandate_end",
            "sort_order",
            "is_active",
        ]

    def get_photo_url(self, obj: BoardMember) -> str | None:
        return absolute_media_url(self.context.get("request"), obj.photo)


class BoardMemberWriteSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120)
    role = serializers.CharField(max_length=120)
    mandate_start = serializers.DateField()
    mandate_end = serializers.DateField()
    sort_order = serializers.IntegerField(required=False, default=0, min_value=0)
    is_active = serializers.BooleanField(required=False, default=True)
    photo = serializers.ImageField(required=False)


class BoardMemberUpdateSerializer(BoardMemberWriteSerializer):
    name = serializers.CharField(max_length=120, required=False)
    role = serializers.CharField(max_length=120, required=False)
    mandate_start = serializers.DateField(required=False)
    mandate_end = serializers.DateField(required=False)


class FaqItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FaqItem
        fields = ["id", "question", "answer", "sort_order", "is_published"]


class FaqThemeSerializer(serializers.ModelSerializer):
    items = FaqItemSerializer(many=True, read_only=True)

    class Meta:
        model = FaqTheme
        fields = ["id", "title", "sort_order", "items"]


class FaqThemeWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=120)
    sort_order = serializers.IntegerField(required=False, default=0, min_value=0)
    is_active = serializers.BooleanField(required=False, default=True)


class FaqThemeUpdateSerializer(FaqThemeWriteSerializer):
    title = serializers.CharField(max_length=120, required=False)


class FaqItemWriteSerializer(serializers.Serializer):
    theme_id = serializers.IntegerField()
    question = serializers.CharField(max_length=255)
    answer = serializers.CharField()
    sort_order = serializers.IntegerField(required=False, default=0, min_value=0)
    is_published = serializers.BooleanField(required=False, default=True)

    def validate_theme_id(self, value: int) -> int:
        if not FaqTheme.objects.filter(pk=value).exists():
            raise serializers.ValidationError("Tema inválido.")
        return value


class FaqItemUpdateSerializer(serializers.Serializer):
    theme_id = serializers.IntegerField(required=False)
    question = serializers.CharField(max_length=255, required=False)
    answer = serializers.CharField(required=False)
    sort_order = serializers.IntegerField(required=False, min_value=0)
    is_published = serializers.BooleanField(required=False)

    def validate_theme_id(self, value: int) -> int:
        if not FaqTheme.objects.filter(pk=value).exists():
            raise serializers.ValidationError("Tema inválido.")
        return value
