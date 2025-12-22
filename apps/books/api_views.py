"""API ViewSet для книг"""
from rest_framework import viewsets, generics, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404

from .models import Book, Author, Genre, Favorite, ReadingList
from .serializers import (
    BookListSerializer, BookDetailSerializer, BookCreateSerializer,
    AuthorSerializer, GenreSerializer, FavoriteSerializer,
    ReadingListSerializer, BookSearchSerializer
)
from apps.core.permissions import IsOwnerOrReadOnly
from apps.core.pagination import StandardResultsSetPagination
from .scrapers import search_book_by_isbn, search_books_by_title


class BookViewSet(viewsets.ModelViewSet):
    """ViewSet для книг"""
    queryset = Book.objects.filter(is_deleted=False).select_related().prefetch_related(
        'authors', 'genres'
    )
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['genres', 'authors', 'language']
    search_fields = ['title', 'description', 'authors__name']
    ordering_fields = ['created_at', 'average_rating', 'views_count', 'title']
    pagination_class = StandardResultsSetPagination

    def get_serializer_class(self):
        if self.action == 'list':
            return BookListSerializer
        elif self.action == 'create':
            return BookCreateSerializer
        return BookDetailSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def favorite(self, request, pk=None):
        """Добавить/удалить из избранного"""
        book = self.get_object()
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            book=book
        )

        if created:
            return Response({'status': 'added'}, status=status.HTTP_201_CREATED)
        else:
            favorite.delete()
            return Response({'status': 'removed'}, status=status.HTTP_204_NO_CONTENT)


class AuthorViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для авторов"""
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'biography']
    ordering_fields = ['name', 'birth_date', 'created_at']
    pagination_class = StandardResultsSetPagination


class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet для жанров"""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']


class FavoriteViewSet(viewsets.ModelViewSet):
    """ViewSet для избранного"""
    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user).select_related('book')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ReadingListViewSet(viewsets.ModelViewSet):
    """ViewSet для списков чтения"""
    serializer_class = ReadingListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        queryset = ReadingList.objects.filter(
            user=self.request.user).prefetch_related('books')

        # Показываем публичные списки других пользователей
        if self.action == 'list':
            public_lists = ReadingList.objects.filter(
                is_public=True
            ).prefetch_related('books')
            queryset = queryset.union(public_lists)

        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class BookSearchView(generics.ListAPIView):
    """Поиск книг"""
    serializer_class = BookListSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['title', 'description', 'authors__name']
    ordering_fields = ['created_at', 'average_rating', 'views_count', 'title']
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        queryset = Book.objects.filter(is_deleted=False)

        # Получаем параметры поиска
        serializer = BookSearchSerializer(data=self.request.query_params)
        serializer.is_valid(raise_exception=True)

        query = serializer.validated_data.get('query')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(authors__name__icontains=query)
            ).distinct()

        genre = serializer.validated_data.get('genre')
        if genre:
            queryset = queryset.filter(genres__id=genre)

        author = serializer.validated_data.get('author')
        if author:
            queryset = queryset.filter(authors__id=author)

        min_rating = serializer.validated_data.get('min_rating')
        if min_rating:
            queryset = queryset.filter(average_rating__gte=min_rating)

        language = serializer.validated_data.get('language')
        if language:
            queryset = queryset.filter(language=language)

        sort_by = serializer.validated_data.get('sort_by')
        if sort_by:
            queryset = queryset.order_by(sort_by)

        return queryset


class ToggleFavoriteView(generics.GenericAPIView):
    """Переключение статуса избранного"""
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        book = get_object_or_404(Book, pk=pk, is_deleted=False)
        favorite, created = Favorite.objects.get_or_create(
            user=request.user,
            book=book
        )

        if created:
            return Response({'status': 'added'}, status=status.HTTP_201_CREATED)
        else:
            favorite.delete()
            return Response({'status': 'removed'}, status=status.HTTP_204_NO_CONTENT)


class BookReviewListView(generics.ListAPIView):
    """Список отзывов на книгу"""
    permission_classes = [AllowAny]

    def get(self, request, pk):
        from apps.reviews.models import Review
        from apps.reviews.serializers import ReviewSerializer

        book = get_object_or_404(Book, pk=pk, is_deleted=False)
        reviews = Review.objects.filter(book=book).select_related('user')
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class RecommendationView(generics.ListAPIView):
    """Персональные рекомендации"""
    serializer_class = BookListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        user = self.request.user

        # Получаем любимые жанры пользователя
        favorite_genres = user.favorite_genres.all()

        # Получаем книги, которые пользователь уже оценил
        rated_books = Review.objects.filter(
            user=user).values_list('book_id', flat=True)

        # Рекомендуем книги из любимых жанров, которые пользователь еще не читал
        if favorite_genres:
            queryset = Book.objects.filter(
                genres__in=favorite_genres,
                is_deleted=False
            ).exclude(
                id__in=rated_books
            ).distinct()

            # Сортируем по рейтингу
            queryset = queryset.order_by('-average_rating')
        else:
            # Если у пользователя нет любимых жанров, рекомендуем популярные книги
            queryset = Book.objects.filter(
                is_deleted=False,
                average_rating__gte=4.0
            ).exclude(
                id__in=rated_books
            ).order_by('-average_rating', '-views_count')

        return queryset


class PopularBooksView(generics.ListAPIView):
    """Популярные книги"""
    serializer_class = BookListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Book.objects.filter(
            is_deleted=False
        ).order_by('-views_count', '-average_rating')[:20]


class NewBooksView(generics.ListAPIView):
    """Новые книги"""
    serializer_class = BookListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Book.objects.filter(
            is_deleted=False
        ).order_by('-created_at')[:20]


@api_view(['GET'])
@permission_classes([AllowAny])
def search_book_by_isbn_api(request):
    """
    Поиск книги по ISBN через внешние источники

    GET /api/books/search-isbn/?isbn=978-3-16-148410-0
    """
    isbn = request.GET.get('isbn', '').strip()

    if not isbn:
        return Response(
            {'error': 'ISBN parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Проверяем, есть ли книга уже в базе
    from .models import Book
    try:
        # Очищаем ISBN от дефисов
        clean_isbn = isbn.replace('-', '').replace(' ', '')
        book = Book.objects.filter(
            Q(isbn=isbn) | Q(isbn=clean_isbn)
        ).first()

        if book:
            serializer = BookDetailSerializer(book)
            return Response({
                'source': 'local_database',
                'book': serializer.data
            })
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # Ищем во внешних источниках
    try:
        book_data = search_book_by_isbn(isbn)
        if book_data:
            return Response({
                'source': book_data.get('source', 'external'),
                'book': book_data
            })
        else:
            return Response(
                {'error': 'Book not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def search_books_external_api(request):
    """
    Поиск книг по названию во внешних источниках

    GET /api/books/search-external/?title=Harry Potter&author=Rowling
    """
    title = request.GET.get('title', '').strip()
    author = request.GET.get('author', '').strip()
    max_results = int(request.GET.get('max_results', 5))

    if not title:
        return Response(
            {'error': 'title parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        books_data = search_books_by_title(title, author, max_results)
        return Response({
            'count': len(books_data),
            'books': books_data
        })
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_external_book_api(request):
    """
    Сохранение книги из внешнего источника в базу данных

    POST /api/books/save-external/
    Body: {
        "title": "Название книги",
        "authors": ["Автор 1", "Автор 2"],
        "description": "Описание",
        "isbn": "1234567890",
        "publisher": "Издательство",
        "pages_count": 300,
        "language": "en",
        "cover": "https://example.com/cover.jpg",
        "publication_date": "2020",
        "subjects": ["Жанр1", "Жанр2"]
    }
    """
    from .scrapers import save_book_from_external_data

    try:
        book = save_book_from_external_data(request.data)

        if book:
            serializer = BookDetailSerializer(book)
            return Response({
                'status': 'success',
                'message': 'Книга успешно сохранена',
                'book': serializer.data
            }, status=status.HTTP_201_CREATED)
        else:
            return Response(
                {'error': 'Не удалось сохранить книгу'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
