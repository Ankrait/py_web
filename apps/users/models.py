"""Модели пользователей"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from typing import List, Optional, TYPE_CHECKING
from apps.core.models import TimeStampedModel

if TYPE_CHECKING:
    from apps.books.models import Book, Genre


class User(AbstractUser):
    """Расширенная модель пользователя"""
    email = models.EmailField(
        _('email address'),
        unique=True
    )
    phone = models.CharField(
        verbose_name='Телефон',
        max_length=20,
        blank=True
    )
    avatar = models.ImageField(
        verbose_name='Аватар',
        upload_to='avatars/',
        blank=True,
        null=True
    )
    birth_date = models.DateField(
        verbose_name='Дата рождения',
        null=True,
        blank=True
    )
    about = models.TextField(
        verbose_name='О себе',
        blank=True
    )
    favorite_genres = models.ManyToManyField(
        'books.Genre',
        verbose_name='Любимые жанры',
        blank=True
    )
    telegram_id = models.BigIntegerField(
        verbose_name='Telegram ID',
        null=True,
        blank=True,
        unique=True
    )
    is_verified = models.BooleanField(
        verbose_name='Подтвержден',
        default=False
    )
    last_activity = models.DateTimeField(
        verbose_name='Последняя активность',
        null=True,
        blank=True
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-date_joined']

    def __str__(self):
        return f'{self.username} ({self.email})'

    @property
    def full_name(self):
        """Полное имя пользователя"""
        return f'{self.first_name} {self.last_name}'.strip()

    @property
    def books_read_count(self):
        """Количество прочитанных книг"""
        from apps.reviews.models import Review
        return Review.objects.filter(user=self).count()

    @property
    def favorites_count(self):
        """Количество книг в избранном"""
        from apps.books.models import Favorite
        return Favorite.objects.filter(user=self).count()


class UserPreferences(TimeStampedModel):
    """Настройки пользователя"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь'
    )
    language = models.CharField(
        verbose_name='Язык интерфейса',
        max_length=10,
        choices=[
            ('ru', 'Русский'),
            ('en', 'English'),
            ('de', 'Deutsch'),
            ('fr', 'Français'),
        ],
        default='ru'
    )
    theme = models.CharField(
        verbose_name='Тема',
        max_length=20,
        choices=[
            ('light', 'Светлая'),
            ('dark', 'Темная'),
        ],
        default='light'
    )
    email_notifications = models.BooleanField(
        verbose_name='Email уведомления',
        default=True
    )
    telegram_notifications = models.BooleanField(
        verbose_name='Telegram уведомления',
        default=False
    )
    show_email = models.BooleanField(
        verbose_name='Показывать email',
        default=False
    )
    show_phone = models.BooleanField(
        verbose_name='Показывать телефон',
        default=False
    )

    class Meta:
        verbose_name = 'Настройки пользователя'
        verbose_name_plural = 'Настройки пользователей'

    def __str__(self):
        return f'Настройки {self.user.username}'