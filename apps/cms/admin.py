from django.contrib import admin

from apps.cms.models import BoardMember, FaqItem, FaqTheme, Page


class FaqItemInline(admin.TabularInline):
    model = FaqItem
    extra = 0


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "status", "published_at")
    list_filter = ("status",)
    search_fields = ("title", "slug", "summary")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(BoardMember)
class BoardMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "mandate_start", "mandate_end", "sort_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "role")


@admin.register(FaqTheme)
class FaqThemeAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("title",)
    inlines = [FaqItemInline]


@admin.register(FaqItem)
class FaqItemAdmin(admin.ModelAdmin):
    list_display = ("question", "theme", "sort_order", "is_published")
    list_filter = ("is_published", "theme")
    search_fields = ("question", "answer")
