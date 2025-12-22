"""URL конфигурация для API книг"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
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
    # Внешний поиск (должен быть раньше router.urls чтобы избежать конфликта)
    path('books/search-isbn/', api_views.search_book_by_isbn_api, name='search-isbn'),
    path('books/search-external/', api_views.search_books_external_api, name='search-external'),
    path('books/save-external/', api_views.save_external_book_api, name='save-external'),

    # Поиск книг
    path('books/search/', api_views.BookSearchView.as_view(), name='book-search'),
    path('books/<int:pk>/favorite/', api_views.ToggleFavoriteView.as_view(), name='toggle-favorite'),
    path('books/<int:pk>/reviews/', api_views.BookReviewListView.as_view(), name='book-reviews'),

    # Рекомендации
    path('books/recommendations/', api_views.RecommendationView.as_view(), name='recommendations'),
    path('books/popular/', api_views.PopularBooksView.as_view(), name='popular-books'),
    path('books/new/', api_views.NewBooksView.as_view(), name='new-books'),

    # ViewSet'ы (должен быть последним)
    path('', include(router.urls)),
]