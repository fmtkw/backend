from __future__ import annotations

import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.documents.models import Document, DocumentCategory


@pytest.fixture
def category(db):
    return DocumentCategory.objects.get(slug="atas")


@pytest.fixture
def editor(django_user_model):
    return django_user_model.objects.create_user(
        email="docs@fkfmt.test",
        password="Str0ngPass!",
        name="Secretaria Docs",
        role="secretaria",
    )


@pytest.fixture
def auth_client(editor):
    client = APIClient()
    login = client.post(
        reverse("auth-login"),
        {"email": editor.email, "password": "Str0ngPass!"},
        format="json",
    )
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.json()['access']}")
    return client


def _pdf(title: str = "doc.pdf") -> SimpleUploadedFile:
    content = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
    return SimpleUploadedFile(title, content, content_type="application/pdf")


@pytest.mark.django_db
def test_default_categories_seeded():
    assert DocumentCategory.objects.filter(is_default=True).count() == 11
    assert DocumentCategory.objects.filter(slug="editais").exists()


@pytest.mark.django_db
def test_public_list_only_published(category):
    Document.objects.create(
        title="Rascunho",
        reference_year=2026,
        category=category,
        file=_pdf("rascunho.pdf"),
        status=Document.Status.DRAFT,
    )
    published = Document.objects.create(
        title="Ata publicada",
        reference_year=2026,
        category=category,
        file=_pdf("ata.pdf"),
        status=Document.Status.PUBLISHED,
    )

    client = APIClient()
    response = client.get(reverse("documents-list"))
    assert response.status_code == 200
    slugs = [item["slug"] for item in response.json()["results"]]
    assert published.slug in slugs
    assert "rascunho" not in " ".join(slugs)


@pytest.mark.django_db
def test_filter_by_category_and_year(category):
    other = DocumentCategory.objects.get(slug="orcamento")
    Document.objects.create(
        title="Ata 2026",
        reference_year=2026,
        category=category,
        file=_pdf("ata-2026.pdf"),
        status=Document.Status.PUBLISHED,
    )
    Document.objects.create(
        title="Orçamento 2025",
        reference_year=2025,
        category=other,
        file=_pdf("orcamento-2025.pdf"),
        status=Document.Status.PUBLISHED,
    )

    client = APIClient()
    response = client.get(reverse("documents-list"), {"category": "atas", "year": 2026})
    assert response.status_code == 200
    results = response.json()["results"]
    assert len(results) == 1
    assert results[0]["title"] == "Ata 2026"


@pytest.mark.django_db
def test_search_documents(category):
    Document.objects.create(
        title="Ata da assembleia geral",
        reference_year=2026,
        category=category,
        description="Reunião ordinária",
        file=_pdf("assembleia.pdf"),
        status=Document.Status.PUBLISHED,
    )

    client = APIClient()
    response = client.get(reverse("documents-list"), {"q": "assembleia"})
    assert response.status_code == 200
    assert response.json()["count"] == 1


@pytest.mark.django_db
def test_download_published_document(category):
    document = Document.objects.create(
        title="Ata para download",
        reference_year=2026,
        category=category,
        file=_pdf("download.pdf"),
        original_filename="ata-download.pdf",
        status=Document.Status.PUBLISHED,
    )

    client = APIClient()
    response = client.get(reverse("documents-download", kwargs={"slug": document.slug}))
    assert response.status_code == 200
    assert response["Content-Disposition"].startswith("attachment")


@pytest.mark.django_db
def test_draft_not_publicly_accessible(category):
    document = Document.objects.create(
        title="Documento privado",
        reference_year=2026,
        category=category,
        file=_pdf("privado.pdf"),
        status=Document.Status.DRAFT,
    )

    client = APIClient()
    detail = client.get(reverse("documents-detail", kwargs={"slug": document.slug}))
    download = client.get(reverse("documents-download", kwargs={"slug": document.slug}))
    assert detail.status_code == 404
    assert download.status_code == 404


@pytest.mark.django_db
def test_create_document_requires_auth(category):
    client = APIClient()
    response = client.post(
        reverse("documents-manage-list"),
        {
            "title": "Novo documento",
            "reference_year": 2026,
            "category_id": category.pk,
            "status": Document.Status.PUBLISHED,
            "file": _pdf("novo.pdf"),
        },
        format="multipart",
    )
    assert response.status_code == 401


@pytest.mark.django_db
def test_create_document_as_editor(auth_client, category):
    response = auth_client.post(
        reverse("documents-manage-list"),
        {
            "title": "Prestação de contas 2026",
            "reference_year": 2026,
            "category_id": category.pk,
            "description": "Relatório anual",
            "status": Document.Status.PUBLISHED,
            "file": _pdf("prestacao.pdf"),
        },
        format="multipart",
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Prestação de contas 2026"
    assert Document.objects.filter(title="Prestação de contas 2026").exists()


@pytest.mark.django_db
def test_unpublish_document_via_manage_api(auth_client, category):
    document = Document.objects.create(
        title="Documento para despublicar",
        reference_year=2026,
        category=category,
        file=_pdf("despublicar.pdf"),
        status=Document.Status.PUBLISHED,
    )

    client = APIClient()
    response = client.get(reverse("documents-list"))
    assert response.json()["count"] == 1

    patch = auth_client.patch(
        reverse("documents-manage-detail", kwargs={"slug": document.slug}),
        {"status": Document.Status.DRAFT},
        format="json",
    )
    assert patch.status_code == 200
    assert patch.json()["status"] == Document.Status.DRAFT

    client = APIClient()
    response = client.get(reverse("documents-list"))
    assert response.json()["count"] == 0


@pytest.mark.django_db
def test_active_notices_only_within_validity(category):
    editais = DocumentCategory.objects.get(slug="editais")
    today = timezone.localdate()
    active = Document.objects.create(
        title="Edital vigente",
        reference_year=2026,
        category=editais,
        file=_pdf("edital-vigente.pdf"),
        status=Document.Status.PUBLISHED,
        valid_until=today.replace(month=12, day=31),
    )
    Document.objects.create(
        title="Edital expirado",
        reference_year=2025,
        category=editais,
        file=_pdf("edital-expirado.pdf"),
        status=Document.Status.PUBLISHED,
        valid_until=today.replace(month=1, day=1),
    )

    client = APIClient()
    response = client.get(reverse("documents-active-notices"))
    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert active.title in titles
    assert "Edital expirado" not in titles
