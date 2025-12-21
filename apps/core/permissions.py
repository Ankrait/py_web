"""Кастомные разрешения"""
from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Разрешение только для владельца объекта или только для чтения
    """
    def has_object_permission(self, request, view, obj):
        # Разрешены GET, HEAD, OPTIONS запросы
        if request.method in permissions.SAFE_METHODS:
            return True

        # Разрешение, если пользователь является владельцем
        return obj.user == request.user


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Разрешение только для администратора или только для чтения
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user and request.user.is_staff


class IsOwner(permissions.BasePermission):
    """
    Разрешение только для владельца объекта
    """
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user