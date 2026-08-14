from django.contrib import admin

from apps.news.models import NewsArticle, NewsCategory


@admin.register(NewsCategory)
class NewsCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order", "is_active")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "published_at", "author_name")
    list_filter = ("status", "category")
    search_fields = ("title", "summary", "slug")
    prepopulated_fields = {"slug": ("title",)}
