"""Конфигурация приложения users"""
from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.users'
    verbose_name = 'Пользователи'

    def ready(self):
        """Импорт сигналов при готовности приложения"""
        try:
            import apps.users.signals  # noqa: F401
        except ImportError:
            pass