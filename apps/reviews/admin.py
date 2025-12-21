"""Админка для отзывов"""
from django.contrib import admin
from .models import Review, ReviewLike, Comment


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Администрирование отзывов"""
    list_display = [
        'user', 'book', 'rating', 'is_helpful',
        'is_not_helpful', 'created_at'
    ]
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'book__title', 'text']
    readonly_fields = ['is_helpful', 'is_not_helpful', 'created_at']
    raw_id_fields = ['user', 'book']

    fieldsets = (
        (None, {
            'fields': ('user', 'book', 'rating', 'text')
        }),
        ('Статистика', {
            'fields': ('is_helpful', 'is_not_helpful'),
            'classes': ('collapse',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(ReviewLike)
class ReviewLikeAdmin(admin.ModelAdmin):
    """Администрирование оценок отзывов"""
    list_display = ['user', 'review', 'is_helpful', 'created_at']
    list_filter = ['is_helpful', 'created_at']
    search_fields = ['user__username', 'review__book__title']
    readonly_fields = ['created_at']
    raw_id_fields = ['user', 'review']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Администрирование комментариев"""
    list_display = ['user', 'review', 'text_preview', 'parent', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'text', 'review__book__title']
    readonly_fields = ['created_at']
    raw_id_fields = ['user', 'review', 'parent']

    def text_preview(self, obj):
        return obj.text[:50] + '...' if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Текст'