from __future__ import annotations

from rest_framework import serializers

from apps.core.media_urls import absolute_media_url
from apps.wushu.models import Modality


class ModalityListSerializer(serializers.ModelSerializer):
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = Modality
        fields = [
            "id",
            "title",
            "slug",
            "summary",
            "video_url",
            "sort_order",
            "status",
            "published_at",
            "cover_url",
        ]

    def get_cover_url(self, obj: Modality) -> str | None:
        return absolute_media_url(self.context.get("request"), obj.cover_image)


class ModalityDetailSerializer(ModalityListSerializer):
    class Meta(ModalityListSerializer.Meta):
        fields = ModalityListSerializer.Meta.fields + ["body"]


class ModalityWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=120)
    summary = serializers.CharField(required=False, allow_blank=True, default="")
    body = serializers.CharField(required=False, allow_blank=True, default="")
    video_url = serializers.URLField(required=False, allow_blank=True, default="")
    sort_order = serializers.IntegerField(required=False, default=0, min_value=0)
    status = serializers.ChoiceField(choices=Modality._meta.get_field("status").choices)
    published_at = serializers.DateTimeField(required=False)
    cover_image = serializers.ImageField(required=False)


class ModalityUpdateSerializer(ModalityWriteSerializer):
    title = serializers.CharField(max_length=120, required=False)
    status = serializers.ChoiceField(choices=Modality._meta.get_field("status").choices, required=False)
