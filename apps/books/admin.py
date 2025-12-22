"""Админка для книг"""
from django.contrib import admin
from .models import Book, Author, Genre, Favorite, ReadingList


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    """Администрирование авторов"""
    list_display = ['name', 'country', 'books_count', 'created_at']
    list_filter = ['country', 'created_at']
    search_fields = ['name', 'biography']
    readonly_fields = ['books_count']
    prepopulated_fields = {}

    fieldsets = (
        (None, {'fields': ('name',)}),
        ('Биография', {'fields': ('biography',)}),
        ('Даты', {'fields': ('birth_date', 'death_date')}),
        ('Дополнительно', {'fields': ('photo', 'country')}),
    )


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    """Администрирование жанров"""
    list_display = ['name', 'parent', 'created_at']
    list_filter = ['parent', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


class BookAuthorInline(admin.TabularInline):
    """Инлайн для авторов книги"""
    model = Book.authors.through
    extra = 1
    verbose_name = 'Автор'
    verbose_name_plural = 'Авторы'


class BookGenreInline(admin.TabularInline):
    """Инлайн для жанров книги"""
    model = Book.genres.through
    extra = 1
    verbose_name = 'Жанр'
    verbose_name_plural = 'Жанры'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """Администрирование книг"""
    list_display = [
        'title', 'authors_list', 'average_rating',
        'rating_count', 'language', 'views_count', 'created_at'
    ]
    list_filter = ['language', 'genres', 'created_at']
    search_fields = ['title', 'description', 'authors__name']
    readonly_fields = ['average_rating', 'rating_count', 'views_count']
    filter_horizontal = ['authors', 'genres']
    inlines = [BookAuthorInline, BookGenreInline]

    fieldsets = (
        (None, {
            'fields': ('title', 'description', 'isbn')
        }),
        ('Авторы и жанры', {
            'fields': ('authors', 'genres')
        }),
        ('Публикация', {
            'fields': ('publication_date', 'publisher', 'pages_count', 'language')
        }),
        ('Медиа', {
            'fields': ('cover', 'cover_url')
        }),
        ('Статистика', {
            'fields': ('average_rating', 'rating_count', 'views_count'),
            'classes': ('collapse',)
        }),
    )

    def authors_list(self, obj):
        return obj.authors_list
    authors_list.short_description = 'Авторы'


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """Администрирование избранного"""
    list_display = ['user', 'book', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'book__title']
    readonly_fields = ['created_at']


@admin.register(ReadingList)
class ReadingListAdmin(admin.ModelAdmin):
    """Администрирование списков чтения"""
    list_display = ['name', 'user', 'books_count', 'is_public', 'created_at']
    list_filter = ['is_public', 'created_at']
    search_fields = ['name', 'user__username', 'description']
    readonly_fields = ['books_count', 'created_at']
    filter_horizontal = ['books']

    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'user', 'is_public')
        }),
        ('Книги', {
            'fields': ('books',)
        }),
        ('Статистика', {
            'fields': ('books_count', 'created_at'),
            'classes': ('collapse',)
        }),
    )