"""URL конфигурация для отзывов"""
from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    # Отзывы
    path('add/<int:book_id>/', views.add_review, name='add'),
    path('form/<int:book_id>/', views.review_form, name='form'),
    path('delete/<int:review_id>/', views.delete_review, name='delete'),
    path('like/<int:review_id>/', views.like_review, name='like'),

    # Комментарии
    path('comment/add/<int:review_id>/', views.add_comment, name='add_comment'),
]