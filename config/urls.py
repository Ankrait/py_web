"""URL конфигурация проекта"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Админка
    path('admin/', admin.site.urls),

    # Главная страница
    path('', RedirectView.as_view(url='/books/', permanent=False)),

    # Приложения
    path('books/', include('apps.books.urls')),
    path('users/', include('apps.users.urls')),
    path('reviews/', include('apps.reviews.urls')),
    path('recommendations/', include('apps.recommendations.urls')),
    # path('api/', include('apps.books.api_urls')),  # Временно отключен из-за конфликта URL

    # Debug toolbar (временно отключен)
    # path('__debug__/', include('debug_toolbar.urls')),
]

# Для медиа файлов в разработке
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Настройка заголовка админки
admin.site.site_header = 'Администрирование "Что почитать"'
admin.site.site_title = 'Панель администратора'
admin.site.index_title = 'Добро пожаловать в панель администрирования'