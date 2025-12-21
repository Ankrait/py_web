"""URL configuration for recommendations"""
from django.urls import path
from . import views

app_name = 'recommendations'

urlpatterns = [
    # Recommendations
    path('', views.RecommendationView.as_view(), name='recommendations'),
    path('personal/', views.personal_recommendations, name='personal'),
    path('popular/', views.popular_books, name='popular'),
    path('new/', views.new_books, name='new'),
]