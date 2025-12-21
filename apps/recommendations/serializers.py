"""Сериализаторы для рекомендаций"""
from rest_framework import serializers
from .models import RecommendationCache, PopularBooksCache, SimilarBooksCache, UserActivity
from apps.books.serializers import BookListSerializer


class RecommendationCacheSerializer(serializers.ModelSerializer):
    """Сериализатор кэша рекомендаций"""
    user = serializers.StringRelatedField(read_only=True)
    books = serializers.SerializerMethodField()

    class Meta:
        model = RecommendationCache
        fields = ['user', 'books', 'expires_at']

    def get_books(self, obj):
        if obj.book_ids:
            books = Book.objects.filter(id__in=obj.book_ids)
            return BookListSerializer(books, many=True).data
        return []


class PopularBooksCacheSerializer(serializers.ModelSerializer):
    """Сериализатор кэша популярных книг"""
    books = serializers.SerializerMethodField()

    class Meta:
        model = PopularBooksCache
        fields = ['books', 'expires_at', 'updated_at']

    def get_books(self, obj):
        if obj.book_ids:
            books = Book.objects.filter(id__in=obj.book_ids)
            return BookListSerializer(books, many=True).data
        return []


class SimilarBooksCacheSerializer(serializers.ModelSerializer):
    """Сериализатор кэша похожих книг"""
    book = BookListSerializer(read_only=True)
    similar_books = serializers.SerializerMethodField()

    class Meta:
        model = SimilarBooksCache
        fields = ['book', 'similar_books', 'expires_at']

    def get_similar_books(self, obj):
        if obj.similar_book_ids:
            books = Book.objects.filter(id__in=obj.similar_book_ids)
            return BookListSerializer(books, many=True).data
        return []


class UserActivitySerializer(serializers.ModelSerializer):
    """Сериализатор активности пользователя"""
    user = serializers.StringRelatedField(read_only=True)
    book = BookListSerializer(read_only=True)

    class Meta:
        model = UserActivity
        fields = ['user', 'book', 'activity_type', 'weight', 'created_at']