from rest_framework.response import Response
from rest_framework import status
from .models import User
from .auth import decode_token

def is_admin(user) -> bool:
    return user.role.name == "admin"

def is_editor(user) -> bool:
    return user.role.name == "editor"

def get_user_from_request(request):
    """
    Извлекает пользователя из JWT-токена в заголовке Authorization.
    Возвращает (user, error_response).
    Если всё ок — error_response = None.
    """
    auth_header = request.META.get('HTTP_AUTHORIZATION')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None, Response(
            {"error": "Требуется авторизация"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    token = auth_header.split(' ')[1]
    try:
        email = decode_token(token)
        user = User.objects.get(email=email, is_active=True)
        return user, None
    except (ValueError, User.DoesNotExist):
        return None, Response(
            {"error": "Неверный или просроченный токен"},
            status=status.HTTP_401_UNAUTHORIZED
        )