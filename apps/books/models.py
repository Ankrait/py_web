"""Модели для книг"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from django.db.models import Avg
from apps.core.models import TimeStampedModel, SoftDeleteModel


class Genre(TimeStampedModel):
    """Модель жанра"""
    name = models.CharField(
        verbose_name='Название',
        max_length=100,
        unique=True
    )
    description = models.TextField(
        verbose_name='Описание',
        blank=True
    )
    slug = models.SlugField(
        verbose_name='Slug',
        max_length=100,
        unique=True
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='Родительский жанр'
    )

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'
        ordering = ['name']

    def __str__(self):
        return self.name


class Author(TimeStampedModel):
    """Модель автора"""
    name = models.CharField(
        verbose_name='Имя',
        max_length=200
    )
    biography = models.TextField(
        verbose_name='Биография',
        blank=True
    )
    birth_date = models.DateField(
        verbose_name='Дата рождения',
        null=True,
        blank=True
    )
    death_date = models.DateField(
        verbose_name='Дата смерти',
        null=True,
        blank=True
    )
    photo = models.ImageField(
        verbose_name='Фото',
        upload_to='authors/',
        blank=True,
        null=True
    )
    country = models.CharField(
        verbose_name='Страна',
        max_length=100,
        blank=True
    )

    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def books_count(self):
        """Количество книг автора"""
        return self.books.count()


class Book(TimeStampedModel, SoftDeleteModel):
    """Модель книги"""

    LANGUAGE_CHOICES = [
        ('ru', 'Русский'),
        ('en', 'English'),
        ('de', 'Deutsch'),
        ('fr', 'Français'),
    ]

    title = models.CharField(
        verbose_name='Название',
        max_length=500
    )
    description = models.TextField(
        verbose_name='Описание',
        blank=True
    )
    isbn = models.CharField(
        verbose_name='ISBN',
        max_length=20,
        null=True,
        blank=True
    )
    publication_date = models.DateField(
        verbose_name='Дата публикации',
        null=True,
        blank=True
    )
    cover = models.ImageField(
        verbose_name='Обложка',
        upload_to='covers/',
        blank=True,
        null=True
    )
    cover_url = models.URLField(
        verbose_name='Ссылка на обложку',
        max_length=500,
        blank=True,
        null=True
    )
    publisher = models.CharField(
        verbose_name='Издательство',
        max_length=200,
        blank=True
    )
    pages_count = models.PositiveIntegerField(
        verbose_name='Количество страниц',
        null=True,
        blank=True
    )
    language = models.CharField(
        verbose_name='Язык',
        max_length=50,
        choices=LANGUAGE_CHOICES,
        default='ru'
    )
    average_rating = models.DecimalField(
        verbose_name='Средний рейтинг',
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0.00), MaxValueValidator(5.00)]
    )
    rating_count = models.PositiveIntegerField(
        verbose_name='Количество оценок',
        default=0
    )
    views_count = models.PositiveIntegerField(
        verbose_name='Количество просмотров',
        default=0
    )

    # Связи
    authors = models.ManyToManyField(
        Author,
        related_name='books',
        verbose_name='Авторы'
    )
    genres = models.ManyToManyField(
        Genre,
        related_name='books',
        verbose_name='Жанры'
    )

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('books:detail', kwargs={'pk': self.pk})

    def update_rating(self):
        """Обновление среднего рейтинга книги"""
        from apps.reviews.models import Review
        result = Review.objects.filter(book=self).aggregate(
            avg_rating=Avg('rating')
        )
        if result['avg_rating']:
            self.average_rating = round(result['avg_rating'], 2)
            self.rating_count = Review.objects.filter(book=self).count()
        else:
            self.average_rating = 0.00
            self.rating_count = 0
        self.save()

    @property
    def authors_list(self):
        """Список авторов через запятую"""
        return ', '.join([author.name for author in self.authors.all()])

    @property
    def genres_list(self):
        """Список жанров через запятую"""
        return ', '.join([genre.name for genre in self.genres.all()])


class Favorite(TimeStampedModel):
    """Модель избранного"""
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='Пользователь'
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='favorited_by',
        verbose_name='Книга'
    )

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранное'
        unique_together = ['user', 'book']
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.book.title}'


class ReadingList(TimeStampedModel):
    """Модель списка чтения"""
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='reading_lists',
        verbose_name='Пользователь'
    )
    name = models.CharField(
        verbose_name='Название списка',
        max_length=200
    )
    description = models.TextField(
        verbose_name='Описание',
        blank=True
    )
    is_public = models.BooleanField(
        verbose_name='Публичный список',
        default=False
    )
    books = models.ManyToManyField(
        Book,
        related_name='reading_lists',
        verbose_name='Книги',
        blank=True
    )

    class Meta:
        verbose_name = 'Список чтения'
        verbose_name_plural = 'Списки чтения'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.name}'

    @property
    def books_count(self):
        """Количество книг в списке"""
        return self.books.count()