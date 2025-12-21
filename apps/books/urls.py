"""URL конфигурация для книг"""
from django.urls import path
from . import views

app_name = 'books'

urlpatterns = [
    # Книги
    path('', views.BookListView.as_view(), name='list'),
    path('book/<int:pk>/', views.BookDetailView.as_view(), name='detail'),
    path('search/', views.BookListView.as_view(), name='search'),
    path('search-ajax/', views.search_ajax, name='search_ajax'),

    # Авторы
    path('author/<int:pk>/', views.AuthorDetailView.as_view(), name='author_detail'),

    # Жанры
    path('genre/<slug:slug>/', views.genre_books_view, name='genre_books'),

    # Избранное
    path('favorites/', views.favorites_view, name='favorites'),

    # Списки чтения
    path('reading-lists/', views.reading_lists_view, name='reading_lists'),
    path('reading-list/create/', views.ReadingListCreateView.as_view(), name='reading_list_create'),
]