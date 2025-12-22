"""View для отзывов"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse

from .models import Review, ReviewLike, Comment
from apps.books.models import Book


@login_required
def review_form(request, book_id):
    """Форма добавления отзыва"""
    book = get_object_or_404(Book, pk=book_id)

    # Проверяем, есть ли уже отзыв
    existing_review = Review.objects.filter(user=request.user, book=book).first()

    context = {
        'book': book,
        'existing_review': existing_review
    }
    return render(request, 'reviews/add_review.html', context)


@login_required
@require_POST
def add_review(request, book_id):
    """Добавить отзыв на книгу"""
    book = get_object_or_404(Book, pk=book_id)
    rating = request.POST.get('rating')
    text = request.POST.get('text', '')

    if not rating:
        return JsonResponse({'error': 'Оценка обязательна'}, status=400)

    # Проверяем, есть ли уже отзыв
    existing_review = Review.objects.filter(user=request.user, book=book).first()
    if existing_review:
        # Обновляем существующий отзыв
        existing_review.rating = int(rating)
        existing_review.text = text
        existing_review.save()
        messages.success(request, 'Ваш отзыв обновлен!')
    else:
        # Создаем новый отзыв
        Review.objects.create(
            user=request.user,
            book=book,
            rating=int(rating),
            text=text
        )
        messages.success(request, 'Ваш отзыв добавлен!')

    return redirect('books:detail', pk=book_id)


@login_required
@require_POST
def delete_review(request, review_id):
    """Удалить отзыв"""
    review = get_object_or_404(Review, pk=review_id, user=request.user)
    book = review.book
    review.delete()
    messages.success(request, 'Отзыв удален!')
    return redirect('books:detail', pk=book.pk)


@login_required
@require_POST
def like_review(request, review_id):
    """Поставить лайк на отзыв"""
    review = get_object_or_404(Review, pk=review_id)
    is_helpful = request.POST.get('helpful') == 'true'

    # Удаляем предыдущий лайк/дизлайк, если был
    ReviewLike.objects.filter(user=request.user, review=review).delete()

    # Создаем новый лайк/дизлайк
    ReviewLike.objects.create(
        user=request.user,
        review=review,
        is_helpful=is_helpful
    )

    return JsonResponse({
        'helpful': review.is_helpful,
        'not_helpful': review.is_not_helpful
    })


@login_required
@require_POST
def add_comment(request, review_id):
    """Добавить комментарий к отзыву"""
    review = get_object_or_404(Review, pk=review_id)
    text = request.POST.get('text')
    parent_id = request.POST.get('parent_id')

    if not text:
        return JsonResponse({'error': 'Текст комментария обязателен'}, status=400)

    parent = None
    if parent_id:
        parent = get_object_or_404(Comment, pk=parent_id)

    comment = Comment.objects.create(
        user=request.user,
        review=review,
        text=text,
        parent=parent
    )

    return JsonResponse({
        'id': comment.id,
        'text': comment.text,
        'user': comment.user.username,
        'created_at': comment.created_at.strftime('%d.%m.%Y %H:%M'),
        'parent_id': parent_id
    })