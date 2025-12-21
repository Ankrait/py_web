"""
Сигналы для приложения books
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Book, UserActivity
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Book)
def book_post_save(sender, instance, created, **kwargs):
    """
    Обработка сохранения книги
    """
    if created:
        logger.info(f"New book created: {instance.title}")
        # Можно добавить логику для индексации в поисковик или уведомлений
    else:
        logger.info(f"Book updated: {instance.title}")


@receiver(post_delete, sender=Book)
def book_post_delete(sender, instance, **kwargs):
    """
    Обработка удаления книги
    """
    logger.info(f"Book deleted: {instance.title}")
    # Note: Очистка кэша удалена, т.к. Redis не используется
    # from django.core.cache import cache
    # cache.delete(f'book_detail_{instance.id}')
    # cache.delete(f'similar_books_{instance.id}')