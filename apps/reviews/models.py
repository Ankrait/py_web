"""Модели отзывов"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel

User = get_user_model()


class Review(TimeStampedModel):
    """Модель отзыва на книгу"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Пользователь'
    )
    book = models.ForeignKey(
        'books.Book',
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Книга'
    )
    rating = models.PositiveIntegerField(
        verbose_name='Оценка',
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    text = models.TextField(
        verbose_name='Текст отзыва',
        blank=True
    )
    is_helpful = models.PositiveIntegerField(
        verbose_name='Полезно',
        default=0
    )
    is_not_helpful = models.PositiveIntegerField(
        verbose_name='Не полезно',
        default=0
    )

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        unique_together = ['user', 'book']
        ordering = ['-created_at']

    def __str__(self):
        return f'Отзыв {self.user.username} на {self.book.title}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Обновляем рейтинг книги при сохранении отзыва
        self.book.update_rating()


class ReviewLike(TimeStampedModel):
    """Модель лайка/дизлайка на отзыв"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='review_likes',
        verbose_name='Пользователь'
    )
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='likes',
        verbose_name='Отзыв'
    )
    is_helpful = models.BooleanField(
        verbose_name='Полезный отзыв',
        default=True
    )

    class Meta:
        verbose_name = 'Оценка отзыва'
        verbose_name_plural = 'Оценки отзывов'
        unique_together = ['user', 'review']

    def __str__(self):
        action = 'считает полезным' if self.is_helpful else 'считает бесполезным'
        return f'{self.user.username} {action} отзыв на {self.review.book.title}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Обновляем счетчики полезности отзыва
        if self.is_helpful:
            self.review.is_helpful += 1
        else:
            self.review.is_not_helpful += 1
        self.review.save()


class Comment(TimeStampedModel):
    """Модель комментария к отзыву"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Пользователь'
    )
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Отзыв'
    )
    text = models.TextField(
        verbose_name='Текст комментария'
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name='Родительский комментарий'
    )

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']

    def __str__(self):
        return f'Комментарий {self.user.username} к отзыву на {self.review.book.title}'