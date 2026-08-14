from __future__ import annotations

from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.cms.models import Page
from apps.core.publishing import PublicationStatus, sanitize_rich_html
from apps.events.models import Event
from apps.news.models import NewsArticle, NewsCategory


@pytest.fixture
def news_category(db):
    return NewsCategory.objects.get(slug="institucional")


def test_sanitize_rich_html_plain_paragraph():
    assert sanitize_rich_html("<p>Texto da notícia</p>") == "<p>Texto da notícia</p>"


def test_sanitize_rich_html_link_gets_safe_rel():
    cleaned = sanitize_rich_html('<p><a href="https://example.com">Link</a></p>')
    assert 'href="https://example.com"' in cleaned
    assert 'rel="noopener noreferrer"' in cleaned


@pytest.mark.django_db
def test_news_scheduled_not_public_before_date(news_category):
    future = timezone.now() + timedelta(days=7)
    article = NewsArticle.objects.create(
        title="Notícia agendada",
        category=news_category,
        status=PublicationStatus.SCHEDULED,
        published_at=future,
    )

    client = APIClient()
    list_response = client.get(reverse("news-list"))
    detail_response = client.get(reverse("news-detail", kwargs={"slug": article.slug}))

    assert list_response.status_code == 200
    slugs = [item["slug"] for item in list_response.json()["results"]]
    assert article.slug not in slugs
    assert detail_response.status_code == 404


@pytest.mark.django_db
def test_news_public_after_publish(news_category):
    past = timezone.now() - timedelta(hours=1)
    article = NewsArticle.objects.create(
        title="Notícia publicada",
        category=news_category,
        status=PublicationStatus.SCHEDULED,
        published_at=past,
    )

    client = APIClient()
    list_response = client.get(reverse("news-list"))
    detail_response = client.get(reverse("news-detail", kwargs={"slug": article.slug}))

    assert list_response.status_code == 200
    slugs = [item["slug"] for item in list_response.json()["results"]]
    assert article.slug in slugs
    assert detail_response.status_code == 200
    assert detail_response.json()["title"] == "Notícia publicada"


@pytest.mark.django_db
def test_event_next_endpoint():
    now = timezone.now()
    Event.objects.create(
        title="Evento passado",
        event_type=Event.EventType.COURSE,
        starts_at=now - timedelta(days=10),
        ends_at=now - timedelta(days=9),
        city="Cuiabá",
        status=PublicationStatus.PUBLISHED,
    )
    upcoming = Event.objects.create(
        title="Próximo evento",
        event_type=Event.EventType.CHAMPIONSHIP,
        starts_at=now + timedelta(days=5),
        ends_at=now + timedelta(days=6),
        city="Várzea Grande",
        status=PublicationStatus.PUBLISHED,
    )
    Event.objects.create(
        title="Evento futuro distante",
        event_type=Event.EventType.SEMINAR,
        starts_at=now + timedelta(days=30),
        ends_at=now + timedelta(days=31),
        city="Rondonópolis",
        status=PublicationStatus.PUBLISHED,
    )

    client = APIClient()
    response = client.get(reverse("events-next"))

    assert response.status_code == 200
    assert response.json()["slug"] == upcoming.slug
    assert response.json()["title"] == "Próximo evento"


@pytest.mark.django_db
def test_news_search_filter(news_category):
    past = timezone.now() - timedelta(hours=1)
    NewsArticle.objects.create(
        title="Campeonato estadual",
        summary="Resultados finais",
        category=news_category,
        status=PublicationStatus.PUBLISHED,
        published_at=past,
    )
    NewsArticle.objects.create(
        title="Outra notícia",
        summary="Sem relação",
        category=news_category,
        status=PublicationStatus.PUBLISHED,
        published_at=past,
    )

    client = APIClient()
    response = client.get(reverse("news-list"), {"q": "campeonato"})

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()["results"]]
    assert titles == ["Campeonato estadual"]


@pytest.mark.django_db
def test_page_public_by_slug():
    draft = Page.objects.create(
        title="Rascunho interno",
        slug="rascunho-teste",
        status=PublicationStatus.DRAFT,
    )
    published = Page.objects.create(
        title="Contato publicado",
        slug="contato-publico",
        status=PublicationStatus.PUBLISHED,
    )

    client = APIClient()
    draft_response = client.get(reverse("cms-page-detail", kwargs={"slug": draft.slug}))
    published_response = client.get(reverse("cms-page-detail", kwargs={"slug": published.slug}))

    assert draft_response.status_code == 404
    assert published_response.status_code == 200
    assert published_response.json()["title"] == "Contato publicado"
