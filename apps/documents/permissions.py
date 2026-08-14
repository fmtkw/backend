from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.models import User


class IsDocumentEditor(BasePermission):
    """Admin geral e secretaria podem gerenciar documentos e transparência."""

    ALLOWED_ROLES = {User.Role.ADMIN, User.Role.SECRETARIA}

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if getattr(user, "is_admin_role", False):
            return True
        return getattr(user, "role", None) in self.ALLOWED_ROLES


class ReadOnlyOrDocumentEditor(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return IsDocumentEditor().has_permission(request, view)
