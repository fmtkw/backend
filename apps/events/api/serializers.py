from __future__ import annotations

from rest_framework import serializers

from apps.core.media_urls import absolute_media_url
from apps.events.models import Event, EventAttachment


class EventAttachmentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = EventAttachment
        fields = ["id", "label", "file_url", "original_filename", "file_size", "content_type"]

    def get_file_url(self, obj: EventAttachment) -> str | None:
        return absolute_media_url(self.context.get("request"), obj.file)


class EventListSerializer(serializers.ModelSerializer):
    cover_url = serializers.SerializerMethodField()
    resolved_event_status = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "slug",
            "event_type",
            "starts_at",
            "ends_at",
            "city",
            "address",
            "description",
            "event_status",
            "resolved_event_status",
            "status",
            "published_at",
            "cover_url",
            "og_title",
            "og_description",
        ]

    def get_cover_url(self, obj: Event) -> str | None:
        return absolute_media_url(self.context.get("request"), obj.cover_image)

    def get_resolved_event_status(self, obj: Event) -> str:
        return obj.resolved_event_status


class EventDetailSerializer(EventListSerializer):
    attachments = EventAttachmentSerializer(many=True, read_only=True)

    class Meta(EventListSerializer.Meta):
        fields = EventListSerializer.Meta.fields + ["post_event_content", "attachments"]


class EventWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    event_type = serializers.ChoiceField(choices=Event.EventType.choices)
    starts_at = serializers.DateTimeField()
    ends_at = serializers.DateTimeField()
    city = serializers.CharField(max_length=120)
    address = serializers.CharField(required=False, allow_blank=True, default="")
    description = serializers.CharField(required=False, allow_blank=True, default="")
    event_status = serializers.ChoiceField(
        choices=Event.EventStatus.choices,
        default=Event.EventStatus.CONFIRMED,
    )
    status_override = serializers.BooleanField(required=False, default=False)
    post_event_content = serializers.CharField(required=False, allow_blank=True, default="")
    status = serializers.ChoiceField(choices=Event._meta.get_field("status").choices)
    published_at = serializers.DateTimeField(required=False)
    og_title = serializers.CharField(required=False, allow_blank=True, default="")
    og_description = serializers.CharField(required=False, allow_blank=True, default="")
    cover_image = serializers.ImageField(required=False)


class EventUpdateSerializer(EventWriteSerializer):
    title = serializers.CharField(max_length=255, required=False)
    event_type = serializers.ChoiceField(choices=Event.EventType.choices, required=False)
    starts_at = serializers.DateTimeField(required=False)
    ends_at = serializers.DateTimeField(required=False)
    city = serializers.CharField(max_length=120, required=False)
    event_status = serializers.ChoiceField(choices=Event.EventStatus.choices, required=False)
    status = serializers.ChoiceField(choices=Event._meta.get_field("status").choices, required=False)


class EventAttachmentWriteSerializer(serializers.Serializer):
    label = serializers.CharField(max_length=120)
    file = serializers.FileField()
