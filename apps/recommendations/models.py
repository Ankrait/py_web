"""Модели для рекомендаций"""
from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel
from apps.books.models import Book

User = get_user_model()


class RecommendationCache(TimeStampedModel):
    """Кэш рекомендаций для пользователя"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='recommendation_cache',
        verbose_name='Пользователь'
    )
    book_ids = models.JSONField(
        verbose_name='ID рекомендованных книг',
        default=list,
        blank=True
    )
    expires_at = models.DateTimeField(
        verbose_name='Время истечения кэша'
    )

    class Meta:
        verbose_name = 'Кэш рекомендаций'
        verbose_name_plural = 'Кэши рекомендаций'

    def __str__(self):
        return f'Рекомендации для {self.user.username}'


class PopularBooksCache(TimeStampedModel):
    """Кэш популярных книг"""
    book_ids = models.JSONField(
        verbose_name='ID популярных книг',
        default=list,
        blank=True
    )
    expires_at = models.DateTimeField(
        verbose_name='Время истечения кэша'
    )

    class Meta:
        verbose_name = 'Кэш популярных книг'
        verbose_name_plural = 'Кэши популярных книг'

    def __str__(self):
        return f'Популярные книги (обновлено {self.updated_at})'


class SimilarBooksCache(TimeStampedModel):
    """Кэш похожих книг"""
    book = models.OneToOneField(
        Book,
        on_delete=models.CASCADE,
        related_name='similar_cache',
        verbose_name='Книга'
    )
    similar_book_ids = models.JSONField(
        verbose_name='ID похожих книг',
        default=list,
        blank=True
    )
    expires_at = models.DateTimeField(
        verbose_name='Время истечения кэша'
    )

    class Meta:
        verbose_name = 'Кэш похожих книг'
        verbose_name_plural = 'Кэши похожих книг'

    def __str__(self):
        return f'Похожие книги для {self.book.title}'


class UserActivity(TimeStampedModel):
    """Отслеживание активности пользователя для рекомендаций"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activities',
        verbose_name='Пользователь'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='user_activities',
        verbose_name='Книга'
    )
    activity_type = models.CharField(
        verbose_name='Тип активности',
        max_length=20,
        choices=[
            ('view', 'Просмотр'),
            ('favorite', 'Добавление в избранное'),
            ('review', 'Отзыв'),
            ('reading_list', 'Добавление в список чтения'),
        ]
    )
    weight = models.FloatField(
        verbose_name='Вес активности',
        default=1.0,
        help_text='Используется для расчета рекомендаций'
    )

    class Meta:
        verbose_name = 'Активность пользователя'
        verbose_name_plural = 'Активности пользователей'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'activity_type', '-created_at']),
            models.Index(fields=['book', 'activity_type']),
        ]

    def __str__(self):
        return f'{self.user.username} - {self.get_activity_type_display()} - {self.book.title}'