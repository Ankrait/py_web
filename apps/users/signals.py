"""
Сигналы для приложения users
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import UserPreferences
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


@receiver(post_save, sender=User)
def create_user_preferences(sender, instance, created, **kwargs):
    """
    Создаем настройки пользователя при регистрации
    """
    if created:
        try:
            UserPreferences.objects.get_or_create(user=instance)
            logger.info(f"Created preferences for user {instance.username}")
        except Exception as e:
            logger.error(f"Error creating preferences for user {instance.username}: {e}")


@receiver(pre_save, sender=User)
def user_pre_save(sender, instance, **kwargs):
    """
    Обработка данных перед сохранением пользователя
    """
    # Очистка email
    if instance.email:
        instance.email = instance.email.lower().strip()

    # Нормализация username
    if instance.username:
        instance.username = instance.username.lower().strip()