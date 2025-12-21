"""
Кастомные middleware для Django
"""
import logging
import time
import traceback
from typing import Callable, Dict, Any, Awaitable
from django.http import HttpRequest, HttpResponse
from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.http import Http404

logger = logging.getLogger(__name__)


class TimingMiddleware:
    """Middleware для замера времени выполнения запросов"""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        start_time = time.time()
        response = self.get_response(request)
        duration = time.time() - start_time

        # Логируем медленные запросы
        if duration > 1.0:  # Запросы дольше 1 секунды
            logger.warning(
                f"Slow request: {request.method} {request.path} took {duration:.2f}s"
            )

        # Добавляем заголовок с временем выполнения
        response['X-Response-Time'] = f"{duration:.3f}s"
        return response


class SecurityHeadersMiddleware:
    """Middleware для добавления security headers"""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)

        # Добавляем security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'

        if not settings.DEBUG:
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            response['Content-Security-Policy'] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
                "font-src 'self' https://cdnjs.cloudflare.com; "
                "img-src 'self' data: https:; "
                "connect-src 'self'"
            )

        return response


class DetailedErrorMiddleware:
    """Middleware для детального логирования ошибок"""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        try:
            response = self.get_response(request)
            return response
        except Exception as exc:
            # Логируем полную информацию об ошибке
            logger.error(
                f"Unhandled exception at {request.method} {request.path}:\n"
                f"User: {getattr(request, 'user', 'Anonymous')}\n"
                f"Exception: {type(exc).__name__}: {exc}\n"
                f"Traceback:\n{traceback.format_exc()}",
                exc_info=True,
                extra={
                    'request': request,
                    'user_id': getattr(request.user, 'id', None) if hasattr(request, 'user') else None,
                    'path': request.path,
                    'method': request.method,
                }
            )

            # Перевызываем исключение для стандартной обработки Django
            raise


class HealthCheckMiddleware:
    """Middleware для health check endpoint"""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.path == '/health/' or request.path == '/health':
            from django.db import connection

            # Проверяем соединение с БД
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT 1")
                db_status = "OK"
            except Exception as e:
                db_status = f"ERROR: {str(e)}"

            # Note: Redis проверка удалена
            from django.http import JsonResponse
            return JsonResponse({
                'status': 'healthy',
                'database': db_status,
                'version': settings.VERSION if hasattr(settings, 'VERSION') else '1.0.0'
            })

        return self.get_response(request)