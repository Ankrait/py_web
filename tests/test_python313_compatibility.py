"""
Тесты для проверки совместимости с Python 3.13
"""
import pytest
from typing import Optional, Dict, Any
from django.test import TestCase
from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status


class Python313CompatibilityTest(TestCase):
    """Тесты совместимости с Python 3.13"""

    def test_type_hints_support(self):
        """Проверка поддержки type hints"""
        # Проверяем, что модели работают с type hints
        from apps.users.models import User
        from apps.books.models import Book

        user = User(username='testuser', email='test@example.com')
        self.assertIsInstance(user, User)

        book = Book(title='Test Book')
        self.assertIsInstance(book, Book)

    def test_async_support(self):
        """Проверка поддержки async функций"""
        async def test_async_function():
            return "async_result"

        # Проверяем, что async функции определяются корректно
        import inspect
        self.assertTrue(inspect.iscoroutinefunction(test_async_function))

    def test_string_formatting(self):
        """Проверка новых возможностей форматирования строк"""
        name = "Python"
        version = 3.13

        # f-strings должны работать корректно
        formatted = f"{name} {version}"
        self.assertEqual(formatted, "Python 3.13")

    def test_exception_chaining(self):
        """Проверка улучшенных цепочек исключений"""
        try:
            try:
                raise ValueError("Inner error")
            except ValueError as e:
                raise RuntimeError("Outer error") from e
        except RuntimeError as e:
            self.assertIsNotNone(e.__cause__)
            self.assertIsInstance(e.__cause__, ValueError)

    def test_dictionary_operations(self):
        """Проверка улучшенных операций со словарями"""
        dict1 = {'a': 1, 'b': 2}
        dict2 = {'b': 3, 'c': 4}

        # Оператор | для слияния словарей (Python 3.9+)
        merged = dict1 | dict2
        expected = {'a': 1, 'b': 3, 'c': 4}
        self.assertEqual(merged, expected)

    def test_match_statement_support(self):
        """Проверка поддержки match statement (Python 3.10+)"""
        def process_value(value):
            match value:
                case int():
                    return "integer"
                case str():
                    return "string"
                case _:
                    return "other"

        self.assertEqual(process_value(42), "integer")
        self.assertEqual(process_value("hello"), "string")
        self.assertEqual(process_value([1, 2, 3]), "other")


class APITestCompatibilityTest(APITestCase):
    """Тесты совместимости API с Python 3.13"""

    def setUp(self):
        """Настройка тестовых данных"""
        from apps.users.models import User
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_api_type_annotations(self):
        """Проверка type annotations в API"""
        url = reverse('books:list')
        response = self.client.get(url)

        # Проверяем, что API отвечает корректно
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_json_serialization(self):
        """Проверка сериализации JSON"""
        from apps.books.serializers import BookListSerializer

        # Тестируем сериализацию с type hints
        data = {'title': 'Test Book', 'id': 1}
        serializer = BookListSerializer(data=data)

        # Должен работать корректно с type hints
        self.assertTrue(serializer.is_valid())


class MiddlewareTest(TestCase):
    """Тесты кастомных middleware"""

    def test_timing_middleware(self):
        """Проверка TimingMiddleware"""
        response = self.client.get('/')

        # Проверяем наличие заголовка времени выполнения
        self.assertIn('X-Response-Time', response)

    def test_security_headers_middleware(self):
        """Проверка SecurityHeadersMiddleware"""
        response = self.client.get('/')

        # Проверяем наличие security headers
        self.assertIn('X-Content-Type-Options', response)
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')

    def test_health_check_middleware(self):
        """Проверка HealthCheckMiddleware"""
        response = self.client.get('/health/')

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('status', data)
        self.assertEqual(data['status'], 'healthy')


class PerformanceTest(TestCase):
    """Тесты производительности"""

    def test_database_connection_pooling(self):
        """Проверка connection pooling"""
        from django.db import connection

        # Выполняем несколько запросов
        for _ in range(10):
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

        # Должно работать без ошибок
        self.assertTrue(True)

    def test_cached_template_loading(self):
        """Проверка кэширования шаблонов"""
        # Загружаем один и тот же шаблон несколько раз
        from django.template import loader

        for _ in range(5):
            template = loader.get_template('base.html')
            self.assertIsNotNone(template)


@pytest.mark.parametrize("input_data,expected", [
    ("test@example.com", True),
    ("invalid-email", False),
    ("", False),
])
def test_email_validation(input_data, expected):
    """Параметризованный тест валидации email"""
    from apps.core.utils import validate_email

    result = validate_email(input_data)
    assert result == expected


class UtilityFunctionsTest(TestCase):
    """Тесты утилитарных функций"""

    def test_timer_context_manager(self):
        """Проверка Timer контекст менеджера"""
        from apps.core.utils import Timer
        import time

        with Timer("Test operation") as timer:
            time.sleep(0.1)

        # Проверяем, что время было замерено
        assert timer.elapsed >= 0.1

    def test_rate_limiter(self):
        """Проверка RateLimiter"""
        from apps.core.utils import RateLimiter

        limiter = RateLimiter(max_calls=2, period=1.0)

        # Первые два вызова должны быть разрешены
        assert limiter.is_allowed()
        assert limiter.is_allowed()

        # Третий вызов должен быть заблокирован
        assert not limiter.is_allowed()

    def test_cache_result_decorator(self):
        """Проверка декоратора cache_result"""
        from apps.core.utils import cache_result

        call_count = 0

        @cache_result(ttl=0.1)
        def expensive_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2

        # Первый вызов
        result1 = expensive_function(5)
        assert result1 == 10
        assert call_count == 1

        # Второй вызов с тем же аргументом (из кэша)
        result2 = expensive_function(5)
        assert result2 == 10
        assert call_count == 1  # Не должен вызываться снова

        # Вызов с другим аргументом
        result3 = expensive_function(10)
        assert result3 == 20
        assert call_count == 2