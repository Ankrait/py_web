"""Конфигурация приложения books"""
from django.apps import AppConfig


class BooksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.books'
    verbose_name = 'Книги'

    def ready(self):
        """Импорт сигналов при готовности приложения"""
        try:
            import apps.books.signals  # noqa: F401
        except ImportError:
            pass