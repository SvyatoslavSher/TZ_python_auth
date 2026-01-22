from .models import RolePermission, User

def check_user_access(user_id: int, resource_id: int, action: str) -> bool:
    try:
        # Получаем пользователя и его роль
        user = User.objects.get(id=user_id, is_active=True)
        # Проверяем, есть ли у его роли нужное разрешение на ресурс
        return RolePermission.objects.filter(
            role=user.role,
            resource_id=resource_id,
            permission__action=action
        ).exists()
    except User.DoesNotExist:
        return False