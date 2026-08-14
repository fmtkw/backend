from django.contrib import admin

from apps.documents.models import Document, DocumentCategory, PublicResource


@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_default", "is_active", "sort_order", "updated_at")
    list_filter = ("is_default", "is_active")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("sort_order", "name")


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "reference_year",
        "status",
        "published_at",
        "is_likely_scanned",
        "valid_until",
    )
    list_filter = ("status", "category", "reference_year", "is_likely_scanned")
    search_fields = ("title", "slug", "description")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = (
        "original_filename",
        "file_size",
        "content_type",
        "is_likely_scanned",
        "created_at",
        "updated_at",
    )
    ordering = ("-published_at",)


@admin.register(PublicResource)
class PublicResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "reference_year", "amount", "origin", "status", "published_at")
    list_filter = ("status", "reference_year")
    search_fields = ("title", "origin", "purpose")
    filter_horizontal = ("documents",)
    prepopulated_fields = {"slug": ("title",)}
