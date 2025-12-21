"""Админка для пользователей"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, UserPreferences


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Администрирование пользователей"""
    list_display = [
        'username', 'email', 'first_name', 'last_name',
        'is_staff', 'is_active', 'date_joined', 'is_verified'
    ]
    list_filter = [
        'is_staff', 'is_active', 'is_verified', 'date_joined'
    ]
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-date_joined']

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'birth_date', 'about')
        }),
        (_('Avatar'), {'fields': ('avatar',)}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
        (_('Additional info'), {
            'fields': ('telegram_id', 'is_verified', 'last_activity')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'password1', 'password2',
                'first_name', 'last_name'
            ),
        }),
    )


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    """Администрирование настроек пользователей"""
    list_display = ['user', 'language', 'theme', 'email_notifications']
    list_filter = ['language', 'theme',
                   'email_notifications', 'telegram_notifications']
    search_fields = ['user__username', 'user__email']
