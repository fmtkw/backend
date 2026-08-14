from rest_framework.permissions import BasePermission

from apps.accounts.models import User


class IsCmsEditor(BasePermission):
    ALLOWED_ROLES = {User.Role.ADMIN, User.Role.SECRETARIA, User.Role.COMUNICACAO}

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if getattr(user, "is_admin_role", False):
            return True
        return getattr(user, "role", None) in self.ALLOWED_ROLES
