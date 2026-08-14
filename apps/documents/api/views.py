from __future__ import annotations

from django.http import FileResponse, Http404
from django_filters import rest_framework as filters
from rest_framework import generics, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.exceptions import ApplicationError
from apps.documents.api.serializers import (
    DocumentCategorySerializer,
    DocumentCategoryWriteSerializer,
    DocumentDetailSerializer,
    DocumentListSerializer,
    DocumentUpdateSerializer,
    DocumentWriteSerializer,
    PublicResourceSerializer,
    PublicResourceWriteSerializer,
)
from apps.documents.models import Document, DocumentCategory, PublicResource
from apps.documents.permissions import IsDocumentEditor
from apps.documents.selectors import (
    active_notices_public,
    available_years_public,
    categories_public,
    category_by_slug,
    document_by_slug_public,
    filter_documents_public,
    public_resources_public,
)
from apps.documents.services import (
    create_category,
    create_document,
    create_public_resource,
    delete_document,
    get_client_ip,
    update_category,
    update_document,
)


class DocumentFilter(filters.FilterSet):
    category = filters.CharFilter(field_name="category__slug")
    year = filters.NumberFilter(field_name="reference_year")
    q = filters.CharFilter(method="filter_search")
    ordenar = filters.OrderingFilter(
        fields=(
            ("published_at", "published_at"),
            ("reference_year", "reference_year"),
            ("title", "title"),
            ("sort_order", "sort_order"),
        ),
    )

    class Meta:
        model = Document
        fields = ["category", "year"]

    def filter_search(self, queryset, name, value):
        return filter_documents_public(queryset=queryset, search=value)


class CategoryListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = DocumentCategorySerializer
    pagination_class = None

    def get_queryset(self):
        include_empty = self.request.query_params.get("include_empty") == "1"
        return categories_public(include_empty=include_empty)


class CategoryDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug: str):
        category = category_by_slug(slug=slug)
        if not category:
            raise Http404
        serializer = DocumentCategorySerializer(category, context={"request": request})
        years = available_years_public(category_slug=slug)
        return Response({**serializer.data, "available_years": years})


class DocumentListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = DocumentListSerializer
    filterset_class = DocumentFilter

    def get_queryset(self):
        ordering = self.request.query_params.get("ordenar", "-published_at")
        return filter_documents_public(
            category_slug=self.request.query_params.get("category"),
            reference_year=self._parse_year(self.request.query_params.get("year")),
            search=self.request.query_params.get("q"),
            ordering=ordering,
        )

    @staticmethod
    def _parse_year(value: str | None) -> int | None:
        if not value:
            return None
        try:
            return int(value)
        except ValueError:
            return None


class DocumentDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug: str):
        document = document_by_slug_public(slug=slug)
        if not document:
            raise Http404
        serializer = DocumentDetailSerializer(document, context={"request": request})
        return Response(serializer.data)


class DocumentDownloadView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, slug: str):
        document = document_by_slug_public(slug=slug)
        if not document or not document.file:
            raise Http404
        filename = document.original_filename or document.file.name.split("/")[-1]
        inline = document.content_type.startswith("image/")
        return FileResponse(
            document.file.open("rb"),
            as_attachment=not inline,
            filename=filename,
            content_type=document.content_type or "application/octet-stream",
        )


class ActiveNoticesView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = DocumentListSerializer
    pagination_class = None

    def get_queryset(self):
        return active_notices_public()


class AvailableYearsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        category = request.query_params.get("category")
        return Response({"years": available_years_public(category_slug=category)})


class PublicResourceListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = PublicResourceSerializer
    pagination_class = None

    def get_queryset(self):
        queryset = public_resources_public()
        year = self.request.query_params.get("year")
        if year:
            try:
                queryset = queryset.filter(reference_year=int(year))
            except ValueError:
                pass
        return queryset


class ManageCategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsDocumentEditor]
    queryset = DocumentCategory.objects.all()
    pagination_class = None

    def get_serializer_class(self):
        if self.request.method == "POST":
            return DocumentCategoryWriteSerializer
        return DocumentCategorySerializer

    def perform_create(self, serializer):
        category = create_category(
            name=serializer.validated_data["name"],
            description=serializer.validated_data.get("description", ""),
            sort_order=serializer.validated_data.get("sort_order", 0),
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )
        serializer.instance = category


class ManageCategoryDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsDocumentEditor]
    queryset = DocumentCategory.objects.all()
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return DocumentCategoryWriteSerializer
        return DocumentCategorySerializer

    def perform_update(self, serializer):
        category = update_category(
            category=self.get_object(),
            data=serializer.validated_data,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )
        serializer.instance = category


class ManageDocumentListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsDocumentEditor]
    parser_classes = [MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return DocumentWriteSerializer
        return DocumentListSerializer

    def get_queryset(self):
        return Document.objects.select_related("category").order_by("-updated_at")

    def create(self, request, *args, **kwargs):
        serializer = DocumentWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        category = DocumentCategory.objects.get(pk=data["category_id"])
        try:
            document = create_document(
                title=data["title"],
                reference_year=data["reference_year"],
                category=category,
                description=data.get("description", ""),
                uploaded_file=data["file"],
                published_at=data.get("published_at"),
                valid_until=data.get("valid_until"),
                sort_order=data.get("sort_order", 0),
                status=data.get("status", Document.Status.DRAFT),
                actor=request.user,
                ip_address=get_client_ip(request),
            )
        except ApplicationError as exc:
            return Response(
                {"code": exc.code, "message": exc.message, "details": {}},
                status=exc.status_code,
            )
        output = DocumentDetailSerializer(document, context={"request": request})
        return Response(output.data, status=status.HTTP_201_CREATED)


class ManageDocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsDocumentEditor]
    lookup_field = "slug"
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_queryset(self):
        return Document.objects.select_related("category")

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return DocumentUpdateSerializer
        return DocumentDetailSerializer

    def update(self, request, *args, **kwargs):
        document = self.get_object()
        serializer = DocumentUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        uploaded_file = data.pop("file", None)
        if "category_id" in data:
            data["category"] = DocumentCategory.objects.get(pk=data.pop("category_id"))
        try:
            document = update_document(
                document=document,
                data=data,
                uploaded_file=uploaded_file,
                actor=request.user,
                ip_address=get_client_ip(request),
            )
        except ApplicationError as exc:
            return Response(
                {"code": exc.code, "message": exc.message, "details": {}},
                status=exc.status_code,
            )
        output = DocumentDetailSerializer(document, context={"request": request})
        return Response(output.data)

    def perform_destroy(self, instance):
        delete_document(
            document=instance,
            actor=self.request.user,
            ip_address=get_client_ip(self.request),
        )


class ManagePublicResourceListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsDocumentEditor]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PublicResourceWriteSerializer
        return PublicResourceSerializer

    def get_queryset(self):
        return PublicResource.objects.prefetch_related("documents").order_by("-updated_at")

    def create(self, request, *args, **kwargs):
        serializer = PublicResourceWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        resource = create_public_resource(
            title=data["title"],
            reference_year=data["reference_year"],
            amount=data["amount"],
            origin=data["origin"],
            purpose=data["purpose"],
            document_ids=data.get("document_ids"),
            status=data.get("status", PublicResource.Status.DRAFT),
            actor=request.user,
            ip_address=get_client_ip(request),
        )
        output = PublicResourceSerializer(resource, context={"request": request})
        return Response(output.data, status=status.HTTP_201_CREATED)
