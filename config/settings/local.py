"""Локальные настройки для разработки"""
from .base import *

# Включаем DEBUG для локальной разработки
DEBUG = True

# Разрешаем все хосты для локальной разработки
ALLOWED_HOSTS = ['*']

# Используем SQLite для локальной разработки
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Отключаем Sentry для локальной разработки
SENTRY_DSN = None

# Локальные настройки медиа
MEDIA_ROOT = BASE_DIR / 'media'
STATIC_ROOT = BASE_DIR / 'static_collected'

# Отключаем требования к HTTPS
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False