"""API ViewSet для рекомендаций"""
from datetime import timedelta
from django.utils import timezone
from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.books.models import Book
from .models import RecommendationCache, PopularBooksCache, SimilarBooksCache, UserActivity
from .serializers import (
    RecommendationCacheSerializer,
    PopularBooksCacheSerializer,
    SimilarBooksCacheSerializer,
    UserActivitySerializer
)
from apps.core.pagination import StandardResultsSetPagination

# Вспомогательные функции (должны быть определены где-то еще)
def generate_recommendations(user):
    """Генерирует рекомендации для пользователя"""
    favorite_genres = user.favorite_genres.all()
    from apps.reviews.models import Review  # Импортируем здесь чтобы избежать циклического импорта
    excluded_books = set(Review.objects.filter(user=user).values_list('book_id', flat=True))
    excluded_books.update(user.favorites.values_list('book_id', flat=True))

    queryset = Book.objects.filter(is_deleted=False).exclude(id__in=excluded_books)

    if favorite_genres:
        return list(queryset.filter(genres__in=favorite_genres).order_by('-average_rating')[:20].values_list('id', flat=True))
    else:
        return list(queryset.filter(average_rating__gte=4.0).order_by('-average_rating', '-views_count')[:20].values_list('id', flat=True))


def get_popular_books():
    """Возвращает ID популярных книг"""
    return list(Book.objects.filter(is_deleted=False, average_rating__gte=3.5, rating_count__gte=5).order_by('-views_count', '-average_rating')[:50].values_list('id', flat=True))


def get_similar_books(book):
    """Возвращает ID похожих книг"""
    genre_books = list(Book.objects.filter(genres__in=book.genres.all(), is_deleted=False).exclude(id=book.id).order_by('-average_rating')[:10].values_list('id', flat=True))
    author_books = list(Book.objects.filter(authors__in=book.authors.all(), is_deleted=False).exclude(id=book.id).order_by('-average_rating')[:10].values_list('id', flat=True))
    return list(dict.fromkeys(genre_books + author_books))


class RecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для рекомендаций"""
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return RecommendationCache.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        return RecommendationCacheSerializer

    @action(detail=False, methods=['get'])
    def for_user(self, request):
        """Получить рекомендации для текущего пользователя"""
        cache, created = RecommendationCache.objects.get_or_create(
            user=request.user,
            defaults={'expires_at': timezone.now() + timedelta(hours=24)}
        )

        if created or cache.expires_at < timezone.now():
            # Генерируем новые рекомендации
            cache.book_ids = generate_recommendations(request.user)
            cache.expires_at = timezone.now() + timedelta(hours=24)
            cache.save()

        serializer = self.get_serializer(cache)
        return Response(serializer.data)


class PopularBooksViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для популярных книг"""
    permission_classes = [AllowAny]
    queryset = PopularBooksCache.objects.all()
    serializer_class = PopularBooksCacheSerializer

    def list(self, request):
        """Получить список популярных книг"""
        cache, created = PopularBooksCache.objects.get_or_create(
            defaults={'expires_at': timezone.now() + timedelta(hours=6)}
        )

        if created or cache.expires_at < timezone.now():
            # Генерируем новый список
            cache.book_ids = get_popular_books()
            cache.expires_at = timezone.now() + timedelta(hours=6)
            cache.save()

        serializer = self.get_serializer(cache)
        return Response(serializer.data['books'])


class SimilarBooksViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для похожих книг"""
    permission_classes = [AllowAny]
    queryset = SimilarBooksCache.objects.all()
    serializer_class = SimilarBooksCacheSerializer

    @action(detail=False, methods=['get'], url_path='for/(?P<book_id>\d+)')
    def for_book(self, request, book_id=None):
        """Получить похожие книги для указанной книги"""
        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            return Response({'error': 'Книга не найдена'}, status=404)

        cache, created = SimilarBooksCache.objects.get_or_create(
            book=book,
            defaults={'expires_at': timezone.now() + timedelta(days=1)}
        )

        if created or cache.expires_at < timezone.now():
            # Генерируем список похожих книг
            cache.similar_book_ids = get_similar_books(book)
            cache.expires_at = timezone.now() + timedelta(days=1)
            cache.save()

        serializer = self.get_serializer(cache)
        return Response(serializer.data['similar_books'])


# View функции для HTML страниц
from django.shortcuts import render
from django.http import JsonResponse
from django.views import generic


class RecommendationView(generic.TemplateView):
    """Главная страница рекомендаций"""
    template_name = 'recommendations/index.html'


def personal_recommendations(request):
    """Персональные рекомендации для пользователя"""
    if request.user.is_authenticated:
        recommended_ids = generate_recommendations(request.user)
        books = Book.objects.filter(id__in=recommended_ids, is_deleted=False)
        context = {
            'books': books[:10],  # Показываем первые 10
            'title': 'Ваши рекомендации'
        }
        return render(request, 'books/list_partial.html', context)
    else:
        return JsonResponse({'error': 'Требуется авторизация'}, status=401)


def popular_books(request):
    """Популярные книги"""
    popular_ids = get_popular_books()
    books = Book.objects.filter(id__in=popular_ids, is_deleted=False).order_by('-views_count')[:20]
    context = {
        'books': books,
        'title': 'Популярные книги'
    }
    return render(request, 'books/list_partial.html', context)


def new_books(request):
    """Новые книги"""
    books = Book.objects.filter(is_deleted=False).order_by('-created_at')[:20]
    context = {
        'books': books,
        'title': 'Новые поступления'
    }
    return render(request, 'books/list_partial.html', context)