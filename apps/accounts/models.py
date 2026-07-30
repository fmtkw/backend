from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.accounts.managers import UserManager
from apps.core.models import TimeStampedModel


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrador geral"
        SECRETARIA = "secretaria", "Secretaria"
        FINANCEIRO = "financeiro", "Financeiro"
        COMUNICACAO = "comunicacao", "Comunicação"
        COMISSAO_TECNICA = "comissao_tecnica", "Comissão técnica"
        REPRESENTANTE = "representante", "Representante de entidade"
        FILIADO = "filiado", "Filiado"

    email = models.EmailField("e-mail", unique=True)
    name = models.CharField("nome", max_length=255)
    role = models.CharField(
        "perfil",
        max_length=32,
        choices=Role.choices,
        default=Role.FILIADO,
        db_index=True,
    )
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        verbose_name = "usuário"
        verbose_name_plural = "usuários"
        ordering = ["email"]

    def __str__(self) -> str:
        return self.email

    @property
    def is_admin_role(self) -> bool:
        return self.role == self.Role.ADMIN or self.is_superuser
