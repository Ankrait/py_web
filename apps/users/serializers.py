"""Сериализаторы для API пользователей"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserPreferences

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор пользователя"""
    full_name = serializers.ReadOnlyField()
    books_read_count = serializers.ReadOnlyField()
    favorites_count = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'full_name', 'phone', 'birth_date', 'about', 'avatar',
            'books_read_count', 'favorites_count', 'date_joined',
            'last_login', 'is_verified'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'is_verified']


class UserPreferencesSerializer(serializers.ModelSerializer):
    """Сериализатор настроек пользователя"""
    class Meta:
        model = UserPreferences
        exclude = ['user']


class UserCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания пользователя"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'password', 'password_confirm'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Пароли не совпадают")
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        UserPreferences.objects.create(user=user)
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Сериализатор обновления пользователя"""
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'email', 'phone',
            'birth_date', 'about', 'avatar'
        ]


class UserProfileSerializer(serializers.ModelSerializer):
    """Сериализатор профиля пользователя с дополнительными полями"""
    preferences = UserPreferencesSerializer(read_only=True)
    favorite_genres = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'full_name', 'phone', 'birth_date', 'about', 'avatar',
            'preferences', 'favorite_genres', 'date_joined',
            'last_login', 'is_verified', 'books_read_count',
            'favorites_count'
        ]