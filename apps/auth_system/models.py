from django.db import models

class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)  # admin, editor, viewer
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class User(models.Model):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.email

class Resource(models.Model):
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} ({self.type})"

class Permission(models.Model):
    action = models.CharField(max_length=50)  # "read", "write", "delete"

    def __str__(self):
        return self.action

class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('role', 'resource', 'permission')
        verbose_name = "Role Permission"
        verbose_name_plural = "Role Permissions"

    def __str__(self):
        return f"{self.role.name} → {self.resource.name} [{self.permission.action}]"

# Черный список для токенов
class BlacklistedToken(models.Model):
    token = models.CharField(max_length=500)
    blacklisted_at = models.DateTimeField(auto_now_add=True)