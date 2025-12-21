"""URL конфигурация для API книг"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.urlpatterns import format_suffix_patterns
from . import api_views

# Создаем роутер
router = DefaultRouter()

# Регистрируем ViewSets
router.register(r'books', api_views.BookViewSet, basename='book')
router.register(r'authors', api_views.AuthorViewSet, basename='author')
router.register(r'genres', api_views.GenreViewSet, basename='genre')
router.register(r'favorites', api_views.FavoriteViewSet, basename='favorite')
router.register(r'reading-lists', api_views.ReadingListViewSet, basename='reading-list')

# URL patterns
urlpatterns = [
    path('', include(router.urls)),

    # Поиск книг
    path('books/search/', api_views.BookSearchView.as_view(), name='book-search'),
    path('books/<int:pk>/favorite/', api_views.ToggleFavoriteView.as_view(), name='toggle-favorite'),
    path('books/<int:pk>/reviews/', api_views.BookReviewListView.as_view(), name='book-reviews'),

    # Рекомендации
    path('books/recommendations/', api_views.RecommendationView.as_view(), name='recommendations'),
    path('books/popular/', api_views.PopularBooksView.as_view(), name='popular-books'),
    path('books/new/', api_views.NewBooksView.as_view(), name='new-books'),
]

# Добавляем форматные суффиксы
urlpatterns = format_suffix_patterns(urlpatterns)