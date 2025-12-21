"""URL конфигурация для рекомендаций"""
from django.urls import path
from . import views

app_name = 'recommendations'

urlpatterns = [
    path('', views.recommendations_view, name='recommendations'),
    path('track/', views.track_activity, name='track_activity'),
]