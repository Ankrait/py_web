"""View для книг"""
from django.shortcuts import render, get_object_or_404
from django.db.models import Q, Avg
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator

from .models import Book, Author, Genre, Favorite, ReadingList
from .forms import BookSearchForm, ReviewForm, ReadingListForm


class BookListView(ListView):
    """Список книг"""
    model = Book
    template_name = 'books/list.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        queryset = Book.objects.select_related().prefetch_related(
            'authors', 'genres'
        ).filter(is_deleted=False)

        # Поиск
        form = BookSearchForm(self.request.GET)
        if form.is_valid():
            query = form.cleaned_data.get('query')
            if query:
                queryset = queryset.filter(
                    Q(title__icontains=query) |
                    Q(authors__name__icontains=query) |
                    Q(description__icontains=query)
                ).distinct()

            # Фильтры
            genre = form.cleaned_data.get('genre')
            if genre:
                queryset = queryset.filter(genres=genre)

            author = form.cleaned_data.get('author')
            if author:
                queryset = queryset.filter(authors=author)

            min_rating = form.cleaned_data.get('min_rating')
            if min_rating:
                queryset = queryset.filter(average_rating__gte=min_rating)

            language = form.cleaned_data.get('language')
            if language:
                queryset = queryset.filter(language=language)

            # Сортировка
            sort_by = form.cleaned_data.get('sort_by')
            if sort_by:
                queryset = queryset.order_by(sort_by)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Сохраняем форму для использования в шаблоне
        form = BookSearchForm(self.request.GET)
        context['form'] = form
        context['genres'] = Genre.objects.all()
        context['popular_books'] = Book.objects.filter(
            is_deleted=False
        ).order_by('-views_count')[:5]

        # Если включен поиск во внешних источниках
        if form.is_valid() and form.cleaned_data.get('search_external'):
            query = form.cleaned_data.get('query')
            author = form.cleaned_data.get('author')

            # Ищем книги во внешних источниках
            from .scrapers import search_books_by_title
            external_books = []

            try:
                # Получаем имя автора если выбран
                author_name = author.name if author else None

                # Ищем до 10 результатов
                external_books = search_books_by_title(
                    title=query or '',
                    author=author_name,
                    max_results=10
                )

                # Форматируем данные для шаблона
                formatted_books = []
                for book in external_books:
                    formatted_book = {
                        'title': book.get('title', ''),
                        'authors': book.get('authors', []),
                        'cover': book.get('cover', None),
                        'description': book.get('description', '')[:200] + '...' if book.get('description') else '',
                        'source': book.get('source', 'unknown'),
                        'external': True
                    }
                    formatted_books.append(formatted_book)

                context['external_books'] = formatted_books

            except Exception as e:
                # Логируем ошибку, но не прерываем работу
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error searching external books: {e}")
                context['external_books'] = []

        return context


class BookDetailView(DetailView):
    """Детальная страница книги"""
    model = Book
    template_name = 'books/detail.html'
    context_object_name = 'book'

    def get_object(self):
        obj = super().get_object()
        # Увеличиваем счетчик просмотров
        Book.objects.filter(pk=obj.pk).update(views_count=obj.views_count + 1)
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book = self.get_object()

        # Получаем отзывы
        from apps.reviews.models import Review
        context['reviews'] = Review.objects.filter(
            book=book
        ).select_related('user').order_by('-created_at')

        # Проверка, находится ли книга в избранном
        if self.request.user.is_authenticated:
            context['is_favorite'] = Favorite.objects.filter(
                user=self.request.user,
                book=book
            ).exists()
            context['review_form'] = ReviewForm()
            context['user_review'] = Review.objects.filter(
                user=self.request.user,
                book=book
            ).first()

        # Похожие книги по жанрам
        similar_genres = book.genres.all()
        if similar_genres:
            context['similar_books'] = Book.objects.filter(
                genres__in=similar_genres,
                is_deleted=False
            ).exclude(pk=book.pk).distinct()[:6]

        # Другие книги тех же авторов
        if book.authors.exists():
            context['author_books'] = Book.objects.filter(
                authors__in=book.authors.all(),
                is_deleted=False
            ).exclude(pk=book.pk).distinct()[:6]

        return context


class AuthorDetailView(DetailView):
    """Детальная страница автора"""
    model = Author
    template_name = 'books/author_detail.html'
    context_object_name = 'author'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        author = self.get_object()

        # Книги автора
        context['books'] = Book.objects.filter(
            authors=author,
            is_deleted=False
        ).order_by('-publication_date')

        # Статистика
        context['books_count'] = context['books'].count()
        if context['books'].exists():
            context['avg_rating'] = context['books'].aggregate(
                avg=Avg('average_rating')
            )['avg'] or 0

        return context


@login_required
def favorites_view(request):
    """Страница с избранными книгами"""
    favorites = Favorite.objects.filter(
        user=request.user
    ).select_related('book').order_by('-created_at')

    paginator = Paginator(favorites, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'books/favorites.html', {
        'page_obj': page_obj,
        'favorites': favorites
    })


class ReadingListCreateView(LoginRequiredMixin, CreateView):
    """Создание списка чтения"""
    model = ReadingList
    form_class = ReadingListForm
    template_name = 'books/reading_list_create.html'
    success_url = reverse_lazy('books:reading_lists')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Список чтения создан!')
        return super().form_valid(form)


@login_required
def reading_lists_view(request):
    """Списки чтения пользователя"""
    lists = ReadingList.objects.filter(
        user=request.user
    ).prefetch_related('books').order_by('-created_at')

    return render(request, 'books/reading_lists.html', {
        'lists': lists
    })


def genre_books_view(request, slug):
    """Книги по жанру"""
    genre = get_object_or_404(Genre, slug=slug)
    books = Book.objects.filter(
        genres=genre,
        is_deleted=False
    ).order_by('-created_at')

    paginator = Paginator(books, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'books/genre_books.html', {
        'genre': genre,
        'page_obj': page_obj
    })


def search_ajax(request):
    """AJAX поиск для подсказок"""
    query = request.GET.get('q', '')
    if len(query) < 2:
        return JsonResponse({'results': []})

    books = Book.objects.filter(
        Q(title__icontains=query) |
        Q(authors__name__icontains=query),
        is_deleted=False
    ).distinct()[:5]

    results = []
    for book in books:
        results.append({
            'id': book.id,
            'title': book.title,
            'authors': book.authors_list,
            'cover': book.cover.url if book.cover else None
        })

    return JsonResponse({'results': results})