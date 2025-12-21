"""
Сигналы для приложения users
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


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


# @receiver(post_save, sender=User)
# def create_user_preferences(sender, instance, created, **kwargs):
#     """
#     Создание настроек пользователя при регистрации
#     """
#     if created:
#         from .models import UserPreferences
#         # Используем get_or_create для гарантии отсутствия дубликатов
#         try:
#             preferences, was_created = UserPreferences.objects.get_or_create(user=instance)
#             if was_created:
#                 logger.info(f"Created UserPreferences for user {instance.username} (ID: {instance.id})")
#             else:
#                 logger.warning(f"UserPreferences already exists for user {instance.username} (ID: {instance.id})")
#         except Exception as e:
#             logger.error(f"Error creating UserPreferences for user {instance.username}: {str(e)}")
#             logger.error(f"User instance ID: {instance.id}")
#             logger.error(f"Exception type: {type(e)}")
