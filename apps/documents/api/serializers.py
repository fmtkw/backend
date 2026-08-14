from __future__ import annotations

from rest_framework import serializers

from apps.documents.models import Document, DocumentCategory, PublicResource


class DocumentCategorySerializer(serializers.ModelSerializer):
    document_count = serializers.SerializerMethodField()

    class Meta:
        model = DocumentCategory
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "is_default",
            "sort_order",
            "document_count",
        ]

    def get_document_count(self, obj: DocumentCategory) -> int:
        return obj.documents.filter(status=Document.Status.PUBLISHED).count()


class DocumentCategoryWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentCategory
        fields = ["name", "description", "sort_order", "is_active"]


class DocumentListSerializer(serializers.ModelSerializer):
    category = DocumentCategorySerializer(read_only=True)
    file_url = serializers.SerializerMethodField()
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "slug",
            "reference_year",
            "published_at",
            "category",
            "description",
            "original_filename",
            "file_size",
            "content_type",
            "is_likely_scanned",
            "valid_until",
            "sort_order",
            "status",
            "file_url",
            "download_url",
        ]

    def get_file_url(self, obj: Document) -> str | None:
        request = self.context.get("request")
        if not obj.file:
            return None
        return request.build_absolute_uri(obj.file.url) if request else obj.file.url

    def get_download_url(self, obj: Document) -> str | None:
        request = self.context.get("request")
        if not request:
            return None
        return request.build_absolute_uri(f"/api/v1/documents/{obj.slug}/download/")


class DocumentDetailSerializer(DocumentListSerializer):
    class Meta(DocumentListSerializer.Meta):
        fields = DocumentListSerializer.Meta.fields


class DocumentWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    reference_year = serializers.IntegerField(min_value=1900, max_value=2100)
    category_id = serializers.IntegerField()
    description = serializers.CharField(required=False, allow_blank=True, default="")
    file = serializers.FileField()
    published_at = serializers.DateTimeField(required=False)
    valid_until = serializers.DateField(required=False, allow_null=True)
    sort_order = serializers.IntegerField(required=False, min_value=0, default=0)
    status = serializers.ChoiceField(
        choices=Document.Status.choices,
        default=Document.Status.DRAFT,
    )

    def validate_category_id(self, value: int) -> int:
        if not DocumentCategory.objects.filter(pk=value, is_active=True).exists():
            raise serializers.ValidationError("Categoria inválida.")
        return value


class DocumentUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, required=False)
    reference_year = serializers.IntegerField(min_value=1900, max_value=2100, required=False)
    category_id = serializers.IntegerField(required=False)
    description = serializers.CharField(required=False, allow_blank=True)
    file = serializers.FileField(required=False)
    published_at = serializers.DateTimeField(required=False)
    valid_until = serializers.DateField(required=False, allow_null=True)
    sort_order = serializers.IntegerField(required=False, min_value=0)
    status = serializers.ChoiceField(choices=Document.Status.choices, required=False)

    def validate_category_id(self, value: int) -> int:
        if not DocumentCategory.objects.filter(pk=value, is_active=True).exists():
            raise serializers.ValidationError("Categoria inválida.")
        return value


class PublicResourceDocumentSerializer(serializers.ModelSerializer):
    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = ["id", "title", "slug", "original_filename", "file_size", "download_url"]

    def get_download_url(self, obj: Document) -> str | None:
        request = self.context.get("request")
        if not request:
            return None
        return request.build_absolute_uri(f"/api/v1/documents/{obj.slug}/download/")


class PublicResourceSerializer(serializers.ModelSerializer):
    documents = PublicResourceDocumentSerializer(many=True, read_only=True)

    class Meta:
        model = PublicResource
        fields = [
            "id",
            "title",
            "slug",
            "reference_year",
            "published_at",
            "amount",
            "origin",
            "purpose",
            "documents",
        ]


class PublicResourceWriteSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    reference_year = serializers.IntegerField(min_value=1900, max_value=2100)
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    origin = serializers.CharField(max_length=255)
    purpose = serializers.CharField()
    document_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        allow_empty=True,
    )
    status = serializers.ChoiceField(
        choices=PublicResource.Status.choices,
        default=PublicResource.Status.DRAFT,
    )
