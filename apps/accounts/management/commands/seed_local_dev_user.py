from __future__ import annotations

import os

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User

LOCAL_SETTINGS = "config.settings.local"
DEFAULT_EMAIL = "admin@fkfmt.local"
DEFAULT_PASSWORD = "DevLocal2026!"
DEFAULT_NAME = "Admin Local"


class Command(BaseCommand):
    help = "Cria usuário admin de desenvolvimento. Só funciona com config.settings.local."

    def add_arguments(self, parser):
        parser.add_argument(
            "--email",
            default=os.environ.get("DEV_ADMIN_EMAIL", DEFAULT_EMAIL),
            help=f"E-mail do admin local (padrão: {DEFAULT_EMAIL})",
        )
        parser.add_argument(
            "--password",
            default=os.environ.get("DEV_ADMIN_PASSWORD", DEFAULT_PASSWORD),
            help="Senha do admin local (padrão: variável DEV_ADMIN_PASSWORD ou valor de dev)",
        )
        parser.add_argument(
            "--name",
            default=os.environ.get("DEV_ADMIN_NAME", DEFAULT_NAME),
            help=f"Nome exibido (padrão: {DEFAULT_NAME})",
        )

    def handle(self, *args, **options):
        settings_module = os.environ.get("DJANGO_SETTINGS_MODULE", "")
        if settings_module != LOCAL_SETTINGS:
            raise CommandError(
                f"Comando bloqueado fora do ambiente local. "
                f"Use DJANGO_SETTINGS_MODULE={LOCAL_SETTINGS} (atual: {settings_module!r})."
            )
        if not settings.DEBUG:
            raise CommandError("Comando bloqueado: DEBUG precisa estar True.")

        email = options["email"].strip().lower()
        password = options["password"]
        name = options["name"].strip()

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "name": name,
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
        )

        user.name = name
        user.role = User.Role.ADMIN
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.set_password(password)
        user.save()

        verb = "Criado" if created else "Atualizado"
        self.stdout.write(self.style.SUCCESS(f"{verb} usuário local de desenvolvimento."))
        self.stdout.write(f"  E-mail: {email}")
        self.stdout.write(f"  Senha:  {password}")
        self.stdout.write("  Painel: http://localhost:3000/entrar")
        self.stdout.write("  Django Admin: http://localhost:8000/django-admin/")
