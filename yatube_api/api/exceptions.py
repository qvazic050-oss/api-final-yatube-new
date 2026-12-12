"""Обработчики исключений приложения API."""

from rest_framework.views import exception_handler
from rest_framework_simplejwt.exceptions import InvalidToken


def custom_exception_handler(exc, context):
    """Привести сообщения об ошибках JWT к спецификации API."""
    response = exception_handler(exc, context)

    if response is not None and isinstance(exc, InvalidToken):
        if response.data.get('detail') == 'Token is invalid':
            response.data['detail'] = 'Token is invalid or expired'

    return response
