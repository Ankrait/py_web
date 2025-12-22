"""Формы для книг"""
from django import forms
from .models import Book, Author, Genre


class BookSearchForm(forms.Form):
    """Форма поиска книг"""
    query = forms.CharField(
        label='Поиск',
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Название книги или автор'
        })
    )
    genre = forms.ModelChoiceField(
        queryset=Genre.objects.all(),
        empty_label='Все жанры',
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    author = forms.ModelChoiceField(
        queryset=Author.objects.all(),
        empty_label='Все авторы',
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    min_rating = forms.ChoiceField(
        choices=[('', 'Любой рейтинг')] + [(i, f'{i} и выше') for i in range(1, 6)],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    language = forms.ChoiceField(
        choices=[('', 'Все языги')] + Book.LANGUAGE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    sort_by = forms.ChoiceField(
        choices=[
            ('', 'По релевантности'),
            ('-created_at', 'Новинки'),
            ('-average_rating', 'По рейтингу'),
            ('title', 'По алфавиту'),
            ('-views_count', 'По популярности'),
        ],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    search_external = forms.BooleanField(
        label='Искать в внешних источниках',
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'id': 'search_external'
        })
    )