from django.contrib import admin

from apps.events.models import Event, EventAttachment


class EventAttachmentInline(admin.TabularInline):
    model = EventAttachment
    extra = 0


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "event_type", "city", "starts_at", "status", "event_status")
    list_filter = ("status", "event_type", "event_status")
    search_fields = ("title", "slug", "city")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [EventAttachmentInline]


@admin.register(EventAttachment)
class EventAttachmentAdmin(admin.ModelAdmin):
    list_display = ("label", "event", "original_filename", "file_size")
    search_fields = ("label", "event__title")
