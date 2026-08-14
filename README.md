# FKF-MT — Backend

API Django da Federação Matogrossense de Kung Fu. Arquitetura: `../about/arquitetura-backend-django.md`.

## Stack

- Django 5 + Django REST Framework
- JWT (SimpleJWT) + roles em `accounts.User`
- PostgreSQL (produção) / SQLite (local padrão)
- Celery + Redis
- Apps por domínio em `apps/`

## Setup rápido

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_local_dev_user   # só local — ver credenciais abaixo
python manage.py runserver
```

**Login local do painel** (`http://localhost:3000/entrar`):

| Campo | Valor padrão |
|---|---|
| E-mail | `admin@fkfmt.local` |
| Senha | `DevLocal2026!` |

O comando `seed_local_dev_user` **só roda** com `DJANGO_SETTINGS_MODULE=config.settings.local`. Em produção ele se recusa a executar.

Alternativa manual: `python manage.py createsuperuser`

Opcional (Postgres + Redis):

```bash
docker compose up -d
# em .env:
# DATABASE_URL=postgres://fkf:fkf@localhost:5432/fkf_mt
# CELERY_TASK_ALWAYS_EAGER=False
```

## Endpoints base

| Método | Path | Auth |
|---|---|---|
| GET | `/healthz` | público |
| GET | `/readyz` | público |
| POST | `/api/v1/auth/login/` | público (throttle) |
| POST | `/api/v1/auth/refresh/` | público |
| GET | `/api/v1/auth/me/` | JWT |
| — | `/django-admin/` | staff (suporte técnico) |

Login espera JSON com `email` e `password` (USERNAME_FIELD).

## Estrutura

```
apps/<dominio>/
  models.py
  selectors.py      # leituras
  services.py       # regras de negócio
  validators.py
  tasks.py
  api/              # serializers, views, urls
```

## Testes

```bash
pytest
```

## Settings

| Módulo | Uso |
|---|---|
| `config.settings.local` | desenvolvimento (padrão) |
| `config.settings.production` | produção |
| `config.settings.test` | pytest |
