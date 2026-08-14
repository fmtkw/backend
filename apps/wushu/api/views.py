from __future__ import annotations

from django.http import Http404
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cms.permissions import IsCmsEditor
from apps.wushu.api.serializers import (
    ModalityDetailSerializer,
    ModalityListSerializer,
    ModalityUpdateSerializer,
    ModalityWriteSerializer,
)
from apps.wushu.models import Modality
from apps.wushu.selectors import modalities_public_queryset, modality_by_slug_public
from apps.wushu.services import create_modality, delete_modality, get_client_ip, update_modality


class ModalityListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ModalityListSerializer
    pagination_class = None

    def get_queryset(self):
        return modalities_public_queryset()


class ModalityDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug: str):
        modality = modality_by_slug_public(slug=slug)
        if not modality:
            raise Http404
        return Response(ModalityDetailSerializer(modality, context={"request": request}).data)


class ManageModalityListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return ModalityWriteSerializer
        return ModalityListSerializer

    def get_queryset(self):
        return Modality.objects.order_by("sort_order", "title")

    def create(self, request, *args, **kwargs):
        serializer = ModalityWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        modality = create_modality(
            title=data["title"],
            summary=data.get("summary", ""),
            body=data.get("body", ""),
            video_url=data.get("video_url", ""),
            sort_order=data.get("sort_order", 0),
            status=data.get("status"),
            published_at=data.get("published_at"),
            cover_image=data.get("cover_image"),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            ModalityDetailSerializer(modality, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManageModalityDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCmsEditor]
    lookup_field = "slug"
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return Modality.objects.all()

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return ModalityUpdateSerializer
        return ModalityDetailSerializer

    def update(self, request, *args, **kwargs):
        modality = self.get_object()
        serializer = ModalityUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        cover_image = data.pop("cover_image", None)
        modality = update_modality(
            modality=modality,
            data=data,
            cover_image=cover_image,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(ModalityDetailSerializer(modality, context={"request": request}).data)

    def perform_destroy(self, instance):
        delete_modality(
            modality=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )
