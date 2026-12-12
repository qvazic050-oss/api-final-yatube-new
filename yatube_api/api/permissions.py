"""Права доступа приложения API."""

from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """Разрешить изменение объекта только его автору."""

    def has_object_permission(self, request, view, obj):
        """Проверить права доступа к объекту."""
        return (
            request.method in permissions.SAFE_METHODS
            or obj.author == request.user
        )
