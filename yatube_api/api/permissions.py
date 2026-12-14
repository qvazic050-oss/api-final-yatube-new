"""Права доступа приложения API."""

from rest_framework import permissions


class IsAuthenticatedAuthorOrReadOnly(
    permissions.IsAuthenticatedOrReadOnly
):
    """Разрешить изменение объекта только аутентифицированному автору."""

    def has_object_permission(self, request, view, authored_object):
        """Проверить права доступа к объекту с автором."""
        return (
            request.method in permissions.SAFE_METHODS
            or authored_object.author == request.user
        )
