from __future__ import annotations

from django.http import Http404
from django_filters import rest_framework as filters
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cms.permissions import IsCmsEditor
from apps.events.api.serializers import (
    EventAttachmentSerializer,
    EventAttachmentWriteSerializer,
    EventDetailSerializer,
    EventListSerializer,
    EventUpdateSerializer,
    EventWriteSerializer,
)
from apps.events.models import Event, EventAttachment
from apps.events.selectors import (
    event_by_slug_public,
    filter_events_public,
    next_upcoming_event_public,
)
from apps.events.services import (
    create_event,
    create_event_attachment,
    delete_event,
    delete_event_attachment,
    get_client_ip,
    update_event,
)


class EventFilter(filters.FilterSet):
    year = filters.NumberFilter(field_name="starts_at", lookup_expr="year")
    type = filters.CharFilter(field_name="event_type")
    city = filters.CharFilter(field_name="city", lookup_expr="icontains")
    q = filters.CharFilter(method="filter_search")

    class Meta:
        model = Event
        fields = ["year", "type", "city"]

    def filter_search(self, queryset, name, value):
        if not value or not value.strip():
            return queryset
        return filter_events_public(search=value)


class EventListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = EventListSerializer
    filterset_class = EventFilter

    def get_queryset(self):
        params = self.request.query_params
        return filter_events_public(
            year=int(params["year"]) if params.get("year") else None,
            event_type=params.get("type"),
            city=params.get("city"),
            search=params.get("q"),
        )


class EventNextView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        event = next_upcoming_event_public()
        if not event:
            raise Http404
        return Response(EventDetailSerializer(event, context={"request": request}).data)


class EventDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug: str):
        event = event_by_slug_public(slug=slug)
        if not event:
            raise Http404
        return Response(EventDetailSerializer(event, context={"request": request}).data)


class ManageEventListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return EventWriteSerializer
        return EventListSerializer

    def get_queryset(self):
        return Event.objects.prefetch_related("attachments").order_by("-updated_at")

    def create(self, request, *args, **kwargs):
        serializer = EventWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        event = create_event(
            title=data["title"],
            event_type=data["event_type"],
            starts_at=data["starts_at"],
            ends_at=data["ends_at"],
            city=data["city"],
            address=data.get("address", ""),
            description=data.get("description", ""),
            event_status=data.get("event_status", Event.EventStatus.CONFIRMED),
            status_override=data.get("status_override", False),
            post_event_content=data.get("post_event_content", ""),
            status=data.get("status"),
            published_at=data.get("published_at"),
            og_title=data.get("og_title", ""),
            og_description=data.get("og_description", ""),
            cover_image=data.get("cover_image"),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            EventDetailSerializer(event, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManageEventDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCmsEditor]
    lookup_field = "slug"
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return Event.objects.prefetch_related("attachments")

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return EventUpdateSerializer
        return EventDetailSerializer

    def update(self, request, *args, **kwargs):
        event = self.get_object()
        serializer = EventUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        cover_image = data.pop("cover_image", None)
        event = update_event(
            event=event,
            data=data,
            cover_image=cover_image,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(EventDetailSerializer(event, context={"request": request}).data)

    def perform_destroy(self, instance):
        delete_event(
            event=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )


class ManageEventAttachmentCreateView(APIView):
    permission_classes = [IsCmsEditor]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, slug: str):
        event = Event.objects.filter(slug=slug).first()
        if not event:
            raise Http404
        serializer = EventAttachmentWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        attachment = create_event_attachment(
            event=event,
            label=data["label"],
            file=data["file"],
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            EventAttachmentSerializer(attachment, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManageEventAttachmentDeleteView(APIView):
    permission_classes = [IsCmsEditor]

    def delete(self, request, slug: str, attachment_id: int):
        attachment = EventAttachment.objects.filter(event__slug=slug, pk=attachment_id).first()
        if not attachment:
            raise Http404
        delete_event_attachment(
            attachment=attachment,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(status=status.HTTP_204_NO_CONTENT)
