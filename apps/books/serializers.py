"""Сериализаторы для API книг"""
from rest_framework import serializers
from .models import Book, Author, Genre, Favorite, ReadingList


class AuthorSerializer(serializers.ModelSerializer):
    """Сериализатор автора"""
    books_count = serializers.ReadOnlyField()

    class Meta:
        model = Author
        fields = [
            'id', 'name', 'biography', 'birth_date', 'death_date',
            'photo', 'country', 'books_count'
        ]


class GenreSerializer(serializers.ModelSerializer):
    """Сериализатор жанра"""
    class Meta:
        model = Genre
        fields = ['id', 'name', 'description', 'slug', 'parent']


class BookListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка книг"""
    authors = AuthorSerializer(many=True, read_only=True)
    genres = GenreSerializer(many=True, read_only=True)
    authors_list = serializers.ReadOnlyField()

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'authors', 'authors_list', 'genres',
            'cover', 'cover_url', 'average_rating', 'rating_count', 'publication_date',
            'language'
        ]


class BookDetailSerializer(serializers.ModelSerializer):
    """Сериализатор для детальной информации о книге"""
    authors = AuthorSerializer(many=True, read_only=True)
    genres = GenreSerializer(many=True, read_only=True)
    authors_list = serializers.ReadOnlyField()
    genres_list = serializers.ReadOnlyField()
    is_favorite = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'description', 'isbn', 'publication_date',
            'cover', 'cover_url', 'publisher', 'pages_count', 'language',
            'authors', 'authors_list', 'genres', 'genres_list',
            'average_rating', 'rating_count', 'views_count',
            'is_favorite', 'created_at', 'updated_at'
        ]
        read_only_fields = ['average_rating', 'rating_count', 'views_count']

    def get_is_favorite(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, book=obj).exists()
        return False


class BookCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания книги"""
    author_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True
    )
    genre_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True
    )

    class Meta:
        model = Book
        fields = [
            'title', 'description', 'isbn', 'publication_date',
            'cover', 'publisher', 'pages_count', 'language',
            'author_ids', 'genre_ids'
        ]

    def create(self, validated_data):
        author_ids = validated_data.pop('author_ids')
        genre_ids = validated_data.pop('genre_ids')

        book = Book.objects.create(**validated_data)
        book.authors.set(author_ids)
        book.genres.set(genre_ids)

        return book


class FavoriteSerializer(serializers.ModelSerializer):
    """Сериализатор избранного"""
    book = BookListSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'book', 'created_at']
        read_only_fields = ['user', 'created_at']


class ReadingListSerializer(serializers.ModelSerializer):
    """Сериализатор списка чтения"""
    books = BookListSerializer(many=True, read_only=True)
    books_count = serializers.ReadOnlyField()

    class Meta:
        model = ReadingList
        fields = [
            'id', 'name', 'description', 'is_public',
            'books', 'books_count', 'created_at'
        ]
        read_only_fields = ['user', 'created_at']


class BookSearchSerializer(serializers.Serializer):
    """Сериализатор для поиска книг"""
    query = serializers.CharField(required=False, max_length=200)
    genre = serializers.IntegerField(required=False)
    author = serializers.IntegerField(required=False)
    min_rating = serializers.IntegerField(required=False, min_value=1, max_value=5)
    language = serializers.CharField(required=False, max_length=50)
    sort_by = serializers.ChoiceField(
        choices=[
            ('', 'По релевантности'),
            ('-created_at', 'Новинки'),
            ('-average_rating', 'По рейтингу'),
            ('title', 'По алфавиту'),
            ('-views_count', 'По популярности'),
        ],
        required=False
    )