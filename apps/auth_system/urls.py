from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    ResourceDetailView, 
    ProfileUpdateView, 
    LogoutView, 
    ProfileDeleteView, 
    AdminRolePermissionView, 
    AdminRolePermissionDeleteView,
    ResourceUpdateView)


urlpatterns = [
    path('register/', RegisterView.as_view()),
    path('login/', LoginView.as_view()),
    path('logout/', LogoutView.as_view()),

    path('resources/<int:resource_id>/', ResourceDetailView.as_view()),
    path('resources/<int:resource_id>/update/', ResourceUpdateView.as_view()),

    path('profile/', ProfileUpdateView.as_view()),
    path('profile/delete', ProfileDeleteView.as_view()),

    path('admin/role-permissions/', AdminRolePermissionView.as_view()),
    path('admin/role-permissions/<int:permission_id>/', AdminRolePermissionDeleteView.as_view()),
]