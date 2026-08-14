from django.urls import path

from apps.events.api.views import (
    EventDetailView,
    EventListView,
    EventNextView,
    ManageEventAttachmentCreateView,
    ManageEventAttachmentDeleteView,
    ManageEventDetailView,
    ManageEventListCreateView,
)

urlpatterns = [
    path("next/", EventNextView.as_view(), name="events-next"),
    path("manage/events/", ManageEventListCreateView.as_view(), name="events-manage-list"),
    path("manage/events/<slug:slug>/", ManageEventDetailView.as_view(), name="events-manage-detail"),
    path(
        "manage/events/<slug:slug>/attachments/",
        ManageEventAttachmentCreateView.as_view(),
        name="events-manage-attachments",
    ),
    path(
        "manage/events/<slug:slug>/attachments/<int:attachment_id>/",
        ManageEventAttachmentDeleteView.as_view(),
        name="events-manage-attachment-delete",
    ),
    path("", EventListView.as_view(), name="events-list"),
    path("<slug:slug>/", EventDetailView.as_view(), name="events-detail"),
]
