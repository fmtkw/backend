from __future__ import annotations

from django.http import Http404
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cms.api.serializers import (
    BoardMemberSerializer,
    BoardMemberUpdateSerializer,
    BoardMemberWriteSerializer,
    FaqItemSerializer,
    FaqItemUpdateSerializer,
    FaqItemWriteSerializer,
    FaqThemeSerializer,
    FaqThemeUpdateSerializer,
    FaqThemeWriteSerializer,
    PageDetailSerializer,
    PageListSerializer,
    PageUpdateSerializer,
    PageWriteSerializer,
)
from apps.cms.models import BoardMember, FaqItem, FaqTheme, Page
from apps.cms.permissions import IsCmsEditor
from apps.cms.selectors import board_members_public, faq_themes_public, page_by_slug_public
from apps.cms.services import (
    create_board_member,
    create_faq_item,
    create_faq_theme,
    create_page,
    delete_board_member,
    delete_faq_item,
    delete_faq_theme,
    delete_page,
    get_client_ip,
    update_board_member,
    update_faq_item,
    update_faq_theme,
    update_page,
)


class PageDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug: str):
        page = page_by_slug_public(slug=slug)
        if not page:
            raise Http404
        return Response(PageDetailSerializer(page, context={"request": request}).data)


class BoardMemberListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = BoardMemberSerializer
    pagination_class = None

    def get_queryset(self):
        return board_members_public()


class FaqListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = FaqThemeSerializer
    pagination_class = None

    def get_queryset(self):
        return faq_themes_public()


class ManagePageListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PageWriteSerializer
        return PageListSerializer

    def get_queryset(self):
        return Page.objects.order_by("slug")

    def create(self, request, *args, **kwargs):
        serializer = PageWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        page = create_page(
            title=data["title"],
            summary=data.get("summary", ""),
            body=data.get("body", ""),
            status=data.get("status"),
            published_at=data.get("published_at"),
            og_title=data.get("og_title", ""),
            og_description=data.get("og_description", ""),
            cover_image=data.get("cover_image"),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            PageDetailSerializer(page, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManagePageDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCmsEditor]
    lookup_field = "slug"
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return Page.objects.all()

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return PageUpdateSerializer
        return PageDetailSerializer

    def update(self, request, *args, **kwargs):
        page = self.get_object()
        serializer = PageUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        cover_image = data.pop("cover_image", None)
        page = update_page(
            page=page,
            data=data,
            cover_image=cover_image,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(PageDetailSerializer(page, context={"request": request}).data)

    def perform_destroy(self, instance):
        delete_page(
            page=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )


class ManageBoardMemberListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return BoardMemberWriteSerializer
        return BoardMemberSerializer

    def get_queryset(self):
        return BoardMember.objects.order_by("sort_order", "name")

    def create(self, request, *args, **kwargs):
        serializer = BoardMemberWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        member = create_board_member(
            name=data["name"],
            role=data["role"],
            mandate_start=data["mandate_start"],
            mandate_end=data["mandate_end"],
            sort_order=data.get("sort_order", 0),
            is_active=data.get("is_active", True),
            photo=data.get("photo"),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            BoardMemberSerializer(member, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManageBoardMemberDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCmsEditor]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return BoardMember.objects.all()

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return BoardMemberUpdateSerializer
        return BoardMemberSerializer

    def update(self, request, *args, **kwargs):
        member = self.get_object()
        serializer = BoardMemberUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        photo = data.pop("photo", None)
        member = update_board_member(
            member=member,
            data=data,
            photo=photo,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(BoardMemberSerializer(member, context={"request": request}).data)

    def perform_destroy(self, instance):
        delete_board_member(
            member=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )


class ManageFaqThemeListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    pagination_class = None

    def get_serializer_class(self):
        if self.request.method == "POST":
            return FaqThemeWriteSerializer
        return FaqThemeSerializer

    def get_queryset(self):
        return FaqTheme.objects.prefetch_related("items").order_by("sort_order", "title")

    def create(self, request, *args, **kwargs):
        serializer = FaqThemeWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        theme = create_faq_theme(
            title=data["title"],
            sort_order=data.get("sort_order", 0),
            is_active=data.get("is_active", True),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            FaqThemeSerializer(theme, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManageFaqThemeDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCmsEditor]
    pagination_class = None

    def get_queryset(self):
        return FaqTheme.objects.prefetch_related("items")

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return FaqThemeUpdateSerializer
        return FaqThemeSerializer

    def update(self, request, *args, **kwargs):
        theme = self.get_object()
        serializer = FaqThemeUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        theme = update_faq_theme(
            theme=theme,
            data=serializer.validated_data,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(FaqThemeSerializer(theme, context={"request": request}).data)

    def perform_destroy(self, instance):
        delete_faq_theme(
            theme=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )


class ManageFaqItemListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCmsEditor]
    pagination_class = None

    def get_serializer_class(self):
        if self.request.method == "POST":
            return FaqItemWriteSerializer
        return FaqItemSerializer

    def get_queryset(self):
        return FaqItem.objects.select_related("theme").order_by("theme__sort_order", "sort_order")

    def create(self, request, *args, **kwargs):
        serializer = FaqItemWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        theme = FaqTheme.objects.get(pk=data["theme_id"])
        item = create_faq_item(
            theme=theme,
            question=data["question"],
            answer=data["answer"],
            sort_order=data.get("sort_order", 0),
            is_published=data.get("is_published", True),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(
            FaqItemSerializer(item, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class ManageFaqItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCmsEditor]
    pagination_class = None

    def get_queryset(self):
        return FaqItem.objects.select_related("theme")

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return FaqItemUpdateSerializer
        return FaqItemSerializer

    def update(self, request, *args, **kwargs):
        item = self.get_object()
        serializer = FaqItemUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        if "theme_id" in data:
            data["theme"] = FaqTheme.objects.get(pk=data.pop("theme_id"))
        item = update_faq_item(
            item=item,
            data=data,
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        return Response(FaqItemSerializer(item, context={"request": request}).data)

    def perform_destroy(self, instance):
        delete_faq_item(
            item=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )
