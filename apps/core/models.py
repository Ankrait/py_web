"""Базовые модели для всех приложений"""
from django.db import models
from django.utils import timezone
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from django.contrib.auth.models import User


class TimeStampedModel(models.Model):
    """Абстрактная модель с временными метками"""
    created_at = models.DateTimeField(
        verbose_name='Дата создания',
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        verbose_name='Дата обновления',
        auto_now=True
    )

    class Meta:
        abstract = True


class SoftDeleteManager(models.Manager):
    """Менеджер для моделей с мягким удалением"""
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class SoftDeleteModel(models.Model):
    """Абстрактная модель с мягким удалением"""
    is_deleted = models.BooleanField(
        verbose_name='Удалено',
        default=False
    )
    deleted_at = models.DateTimeField(
        verbose_name='Дата удаления',
        null=True,
        blank=True
    )

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        """Переопределение метода delete для мягкого удаления"""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()

    def hard_delete(self, using=None, keep_parents=False):
        """Полное удаление из базы данных"""
        super().delete(using=using, keep_parents=keep_parents)


class TitleDescriptionModel(TimeStampedModel):
    """Абстрактная модель с полями title и description"""
    title = models.CharField(
        verbose_name='Заголовок',
        max_length=200
    )
    description = models.TextField(
        verbose_name='Описание',
        blank=True
    )

    class Meta:
        abstract = True

    def __str__(self):
        return self.title