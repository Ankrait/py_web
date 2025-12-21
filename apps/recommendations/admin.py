"""Админка для рекомендаций"""
from django.contrib import admin
from .models import (
    RecommendationCache, PopularBooksCache,
    SimilarBooksCache, UserActivity
)


@admin.register(RecommendationCache)
class RecommendationCacheAdmin(admin.ModelAdmin):
    """Администрирование кэша рекомендаций"""
    list_display = ['user', 'books_count', 'expires_at', 'updated_at']
    list_filter = ['expires_at', 'updated_at']
    search_fields = ['user__username']
    readonly_fields = ['created_at', 'updated_at']

    def books_count(self, obj):
        return len(obj.book_ids) if obj.book_ids else 0
    books_count.short_description = 'Количество книг'


@admin.register(PopularBooksCache)
class PopularBooksCacheAdmin(admin.ModelAdmin):
    """Администрирование кэша популярных книг"""
    list_display = ['books_count', 'expires_at', 'updated_at']
    readonly_fields = ['created_at', 'updated_at']

    def books_count(self, obj):
        return len(obj.book_ids) if obj.book_ids else 0
    books_count.short_description = 'Количество книг'


@admin.register(SimilarBooksCache)
class SimilarBooksCacheAdmin(admin.ModelAdmin):
    """Администрирование кэша похожих книг"""
    list_display = ['book', 'similar_count', 'expires_at', 'updated_at']
    list_filter = ['expires_at', 'updated_at']
    search_fields = ['book__title']
    readonly_fields = ['created_at', 'updated_at']

    def similar_count(self, obj):
        return len(obj.similar_book_ids) if obj.similar_book_ids else 0
    similar_count.short_description = 'Количество похожих книг'


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    """Администрирование активности пользователей"""
    list_display = [
        'user', 'book', 'activity_type', 'weight', 'created_at'
    ]
    list_filter = ['activity_type', 'weight', 'created_at']
    search_fields = ['user__username', 'book__title']
    readonly_fields = ['created_at']
    raw_id_fields = ['user', 'book']

    fieldsets = (
        (None, {
            'fields': ('user', 'book', 'activity_type', 'weight')
        }),
        ('Даты', {
            'fields': ('created_at',)
        }),
    )