"""Сериализаторы для API отзывов"""
from rest_framework import serializers
from .models import Review, ReviewLike, Comment
from apps.books.serializers import BookListSerializer
from apps.users.serializers import UserSerializer


class ReviewSerializer(serializers.ModelSerializer):
    """Сериализатор отзыва"""
    user = UserSerializer(read_only=True)
    book = BookListSerializer(read_only=True)
    is_liked = serializers.SerializerMethodField()
    is_disliked = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            'id', 'user', 'book', 'rating', 'text',
            'is_helpful', 'is_not_helpful', 'created_at',
            'updated_at', 'is_liked', 'is_disliked'
        ]
        read_only_fields = ['is_helpful', 'is_not_helpful']

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return ReviewLike.objects.filter(
                user=request.user,
                review=obj,
                is_helpful=True
            ).exists()
        return False

    def get_is_disliked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return ReviewLike.objects.filter(
                user=request.user,
                review=obj,
                is_helpful=False
            ).exists()
        return False


class ReviewCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания отзыва"""
    class Meta:
        model = Review
        fields = ['book', 'rating', 'text']

    def validate_book(self, value):
        user = self.context['request'].user
        if Review.objects.filter(user=user, book=value).exists():
            raise serializers.ValidationError(
                'Вы уже оставляли отзыв на эту книгу'
            )
        return value


class CommentSerializer(serializers.ModelSerializer):
    """Сериализатор комментария"""
    user = UserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            'id', 'user', 'text', 'parent', 'replies',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['user']

    def get_replies(self, obj):
        if obj.replies.exists():
            return CommentSerializer(
                obj.replies.all(),
                many=True,
                context=self.context
            ).data
        return []


class CommentCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания комментария"""
    class Meta:
        model = Comment
        fields = ['text', 'parent']

    def validate_parent(self, value):
        review_id = self.context.get('review_id')
        if value and value.review.id != review_id:
            raise serializers.ValidationError(
                'Родительский комментарий должен принадлежать этому отзыву'
            )
        return value