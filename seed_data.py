import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tz_python_auth.settings')
django.setup()

from apps.auth_system.models import User, Role, Resource, Permission, RolePermission

# === Создание ролей ===
admin_role = Role.objects.create(name="admin", description="Полный доступ")
editor_role = Role.objects.create(name="editor", description="Редактор: чтение и запись")
viewer_role = Role.objects.create(name="viewer", description="Только чтение")

# === Создание ресурсов ===
resources = [
    Resource.objects.create(name="Финансовый отчёт 2025", type="report"),
    Resource.objects.create(name="План маркетинга", type="document"),
    Resource.objects.create(name="Видеообзор продукта", type="video"),
    Resource.objects.create(name="База клиентов", type="database"),
    Resource.objects.create(name="Внутренние заметки", type="note"),
]

# === Создание разрешений ===
read_perm = Permission.objects.create(action="read")
write_perm = Permission.objects.create(action="write")
delete_perm = Permission.objects.create(action="delete")

# === Назначение прав для ролей ===

# Админ: всё на всё
for res in resources:
    RolePermission.objects.create(role=admin_role, resource=res, permission=read_perm)
    RolePermission.objects.create(role=admin_role, resource=res, permission=write_perm)
    RolePermission.objects.create(role=admin_role, resource=res, permission=delete_perm)

# Редактор: read + write на первые 3 ресурса, delete — нет
for res in resources[:3]:  # первые 3
    RolePermission.objects.create(role=editor_role, resource=res, permission=read_perm)
    RolePermission.objects.create(role=editor_role, resource=res, permission=write_perm)

# Viewer: только read на первые 2 ресурса
for res in resources[:2]:
    RolePermission.objects.create(role=viewer_role, resource=res, permission=read_perm)
# на остальные — никаких прав (доступ запрещён → 403)

# === Создание пользователей ===
users_data = [
    # Админ
    {"email": "admin@example.com", "full_name": "Админ Иван", "password": "admin123", "role": admin_role},
    # Редактор
    {"email": "editor@example.com", "full_name": "Редактор Петр", "password": "editor123", "role": editor_role},
    # Обычные пользователи (все с ролью viewer)
    {"email": "user1@example.com", "full_name": "Пользователь Алексей", "password": "user1", "role": viewer_role},
    {"email": "user2@example.com", "full_name": "Пользователь Иван", "password": "user2", "role": viewer_role},
    {"email": "user3@example.com", "full_name": "Пользователь Александр", "password": "user3", "role": viewer_role},
]

for data in users_data:
    User.objects.create(
        email=data["email"],
        full_name=data["full_name"],
        password=data["password"],
        role=data["role"],
        is_active=True
    )

print(" Тестовые данные созданы:")
print("   - Роли: admin, editor, viewer")
print("   - Ресурсы: 5 шт. (report, document, video, database, note)")
print("   - Права: read / write / delete")
print("   - Пользователи: 1 админ, 1 редактор, 3 viewer'а")