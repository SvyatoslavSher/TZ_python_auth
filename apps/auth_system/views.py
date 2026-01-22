from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import User, Resource, BlacklistedToken, RolePermission
from .serializers import UserRegisterSerializer, UserUpdateSerializer, RolePermissionSerializer
from .auth import create_access_token
from .permissions import check_user_access
from .utils import get_user_from_request, is_admin, is_editor
from .mock_data import get_mock_resource

# Регистрация в системе
class RegisterView(APIView):
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Регистрация успешна"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Вход в систему
class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {"error": "Email и пароль обязательны"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            return Response(
                {"error": "Неверный email"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if user.password != password:
            return Response(
                {"error": "Неверный пароль"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token = create_access_token(user.email)
        return Response({"access_token": token}, status=status.HTTP_200_OK)

# Выход из системы
class LogoutView(APIView):
    def post(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            BlacklistedToken.objects.create(token=token)
        return Response({"message": "Вы вышли из системы"})

# Обновление личной информации пользователем (имя, почта)
class ProfileUpdateView(APIView):
    def put(self, request):
        user, error = get_user_from_request(request)
        if error:
            return error

        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Профиль обновлён",
                "full_name": user.full_name,
                "email": user.email
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Деактивация профиля юзером
class ProfileDeleteView(APIView):
    def delete(self, request):
        user, error = get_user_from_request(request)
        if error:
            return error

        user.is_active = False
        user.save()
        return Response(
            {"message": "Аккаунт успешно деактивирован. Вы больше не можете войти в систему."},
            status=status.HTTP_200_OK
        )

# Получения ресурса по id
class ResourceDetailView(APIView):
    def get(self, request, resource_id):
        user, error = get_user_from_request(request)
        if error:
            return error

        if not check_user_access(user.id, resource_id, "read"):
            return Response({"error": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

        """
        При работе с БД

        resource = get_object_or_404(Resource, id=resource_id)
        return Response({
            "id": resource.id,
            "name": resource.name,
            "type": resource.type,
        })
        """

        resource = get_mock_resource(resource_id)
        if not resource:
            return Response({"error": "Ресурс не найден"}, status=status.HTTP_404_NOT_FOUND)

        return Response({
            "id": resource["id"],
            "name": resource["name"],
            "type": resource["type"],
            "description": resource["description"],
            "content": resource["content"]
        })

# Редактирование ресурса админ или эдитор
class ResourceUpdateView(APIView):
    def put(self, request, resource_id):
        user, error = get_user_from_request(request)
        if error:
            return error

        resource = get_object_or_404(Resource, id=resource_id)

        if not check_user_access(user.id, resource_id, "write"):
            return Response(
                {"error": "У вас нет прав на редактирование этого ресурса"},
                status=status.HTTP_403_FORBIDDEN
            )

        name = request.data.get("name")
        type_ = request.data.get("type")

        if not name and not type_:
            return Response(
                {"error": "Укажите хотя бы одно поле: name или type"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if name:
            resource.name = name
        if type_:
            resource.type = type_

        resource.save()

        return Response({
            "id": resource.id,
            "name": resource.name,
            "type": resource.type,
            "message": "Ресурс успешно обновлён"
        }, status=status.HTTP_200_OK)

# Функционал администратора
class AdminRolePermissionView(APIView):
    """
    GET — список всех правил.
    POST — создать новое правило.
    """

    def get(self, request):
        user, error = get_user_from_request(request)
        if error:
            return error
        if not is_admin(user):
            return Response({"error": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

        permissions = RolePermission.objects.select_related('role', 'resource', 'permission').all()
        serializer = RolePermissionSerializer(permissions, many=True)
        return Response(serializer.data)

    def post(self, request):
        user, error = get_user_from_request(request)
        if error:
            return error
        if not is_admin(user):
            return Response({"error": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

        serializer = RolePermissionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Удаление условия для получения доступа к ресурсу
class AdminRolePermissionDeleteView(APIView):
    def delete(self, request, permission_id):
        user, error = get_user_from_request(request)
        if error:
            return error
        if not is_admin(user):
            return Response({"error": "Доступ запрещён"}, status=status.HTTP_403_FORBIDDEN)

        try:
            rule = RolePermission.objects.get(id=permission_id)
            rule.delete()
            return Response({"message": "Правило удалено"}, status=status.HTTP_204_NO_CONTENT)
        except RolePermission.DoesNotExist:
            return Response({"error": "Правило не найдено"}, status=status.HTTP_404_NOT_FOUND)