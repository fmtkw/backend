import pytest
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_healthz():
    client = APIClient()
    response = client.get(reverse("healthz"))
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.django_db
def test_readyz():
    client = APIClient()
    response = client.get(reverse("readyz"))
    assert response.status_code == 200
    assert response.json()["database"] is True


@pytest.mark.django_db
def test_me_requires_auth():
    client = APIClient()
    response = client.get(reverse("auth-me"))
    assert response.status_code == 401


@pytest.mark.django_db
def test_login_and_me(django_user_model):
    user = django_user_model.objects.create_user(
        email="secretaria@fkfmt.test",
        password="Str0ngPass!",
        name="Secretaria",
        role="secretaria",
    )
    client = APIClient()
    login = client.post(
        reverse("auth-login"),
        {"email": user.email, "password": "Str0ngPass!"},
        format="json",
    )
    assert login.status_code == 200
    access = login.json()["access"]

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    me = client.get(reverse("auth-me"))
    assert me.status_code == 200
    assert me.json()["email"] == user.email
    assert me.json()["role"] == "secretaria"
