"""View для пользователей"""
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator

from .models import User, UserPreferences
from .forms import (
    CustomUserCreationForm,
    CustomAuthenticationForm,
    UserUpdateForm,
    UserPreferencesForm
)


class CustomLoginView(LoginView):
    """Кастомное представление входа"""
    form_class = CustomAuthenticationForm
    template_name = 'users/login.html'
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy('profile')


class CustomLogoutView(LogoutView):
    """Кастомное представление выхода"""
    next_page = 'books:list'


class RegisterView(CreateView):
    """Представление регистрации"""
    model = User
    form_class = CustomUserCreationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        response = super().form_valid(form)
        # Создаем настройки пользователя по умолчанию
        UserPreferences.objects.create(user=self.object)
        messages.success(
            self.request,
            'Регистрация прошла успешно! Теперь вы можете войти.'
        )
        return response


class ProfileView(LoginRequiredMixin, DetailView):
    """Представление профиля пользователя"""
    model = User
    template_name = 'users/profile.html'
    context_object_name = 'user_profile'

    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Получаем последние отзывы пользователя
        from apps.reviews.models import Review
        context['recent_reviews'] = Review.objects.filter(
            user=self.object
        ).select_related('book').order_by('-created_at')[:5]

        # Получаем избранные книги
        from apps.books.models import Favorite
        context['favorite_books'] = Favorite.objects.filter(
            user=self.object
        ).select_related('book').order_by('-added_at')[:6]

        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Представление обновления профиля"""
    model = User
    form_class = UserUpdateForm
    template_name = 'users/profile_update.html'
    success_url = reverse_lazy('users:profile')

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Профиль успешно обновлен!')
        return super().form_valid(form)


class PreferencesUpdateView(LoginRequiredMixin, UpdateView):
    """Представление обновления настроек"""
    model = UserPreferences
    form_class = UserPreferencesForm
    template_name = 'users/preferences.html'
    success_url = reverse_lazy('users:profile')

    def get_object(self):
        preferences, created = UserPreferences.objects.get_or_create(
            user=self.request.user
        )
        return preferences

    def form_valid(self, form):
        messages.success(self.request, 'Настройки успешно обновлены!')
        return super().form_valid(form)


@login_required
def add_to_favorites(request, book_id):
    """Добавить книгу в избранное"""
    from apps.books.models import Book, Favorite

    book = get_object_or_404(Book, id=book_id)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        book=book
    )

    if created:
        messages.success(request, f'Книга "{book.title}" добавлена в избранное')
    else:
        messages.info(request, f'Книга "{book.title}" уже в избранном')

    return redirect(request.META.get('HTTP_REFERER', 'books:detail'))


@login_required
def remove_from_favorites(request, book_id):
    """Удалить книгу из избранного"""
    from apps.books.models import Book, Favorite

    book = get_object_or_404(Book, id=book_id)
    try:
        favorite = Favorite.objects.get(user=request.user, book=book)
        favorite.delete()
        messages.success(request, f'Книга "{book.title}" удалена из избранного')
    except Favorite.DoesNotExist:
        messages.error(request, 'Книга не найдена в избранном')

    return redirect(request.META.get('HTTP_REFERER', 'books:favorites'))