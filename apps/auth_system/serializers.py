from rest_framework import serializers
from .models import User, Resource, RolePermission

class UserRegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Пароли не совпадают")
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError("Email уже зарегистрирован")
        return data

    def create(self, validated_data):
        user = User(
            full_name=validated_data['full_name'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        user.save()
        return user
    
class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['full_name', 'email']
        extra_kwargs = {
            'email': {'required': False},
            'full_name': {'required': False}
        }

    def validate_email(self, value):
        # Получаем текущего пользователя из instance (он уже передан!)
        user = self.instance  # ← это тот самый user из view
        if User.objects.filter(email=value).exclude(id=user.id).exists():
            raise serializers.ValidationError("Email уже используется другим пользователем")
        return value

class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ['id', 'name', 'type']

class RolePermissionSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    permission_action = serializers.CharField(source='permission.action', read_only=True)

    class Meta:
        model = RolePermission
        fields = ['id', 'role', 'resource', 'permission', 'role_name', 'resource_name', 'permission_action']
        extra_kwargs = {
            'role': {'write_only': True},
            'resource': {'write_only': True},
            'permission': {'write_only': True},
        }