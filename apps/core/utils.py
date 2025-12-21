"""
Утилиты для работы с приложением
"""
import asyncio
from typing import Any, Dict, List, Optional, Union, TypeVar, Callable
from functools import wraps
from concurrent.futures import ThreadPoolExecutor
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


def async_to_sync(func: Callable[..., Any]) -> Callable[..., Any]:
    """
    Декоратор для выполнения async функций в sync контексте
    """
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        return loop.run_until_complete(func(*args, **kwargs))

    return wrapper


def run_in_thread(func: Callable[..., T]) -> Callable[..., T]:
    """
    Декоратор для выполнения функции в отдельном потоке
    """
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(func, *args, **kwargs)
            return future.result()

    return wrapper


def safe_getattr(obj: Any, attr: str, default: Any = None) -> Any:
    """
    Безопасное получение атрибута объекта
    """
    try:
        return getattr(obj, attr, default)
    except Exception as e:
        logger.warning(f"Error getting attribute {attr}: {e}")
        return default


def safe_dict_get(d: Dict[str, Any], key: str, default: Any = None) -> Any:
    """
    Безопасное получение значения из словаря
    """
    try:
        return d.get(key, default)
    except Exception as e:
        logger.warning(f"Error getting key {key} from dict: {e}")
        return default


def flatten_dict(d: Dict[str, Any], parent_key: str = '', sep: str = '.') -> Dict[str, Any]:
    """
    Рекурсивное сглаживание вложенного словаря
    """
    items: List[tuple[str, Any]] = []

    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))

    return dict(items)


def chunk_list(lst: List[T], chunk_size: int) -> List[List[T]]:
    """
    Разделение списка на чанки
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def sanitize_string(s: str, max_length: Optional[int] = None) -> str:
    """
    Очистка строки
    """
    if not isinstance(s, str):
        s = str(s)

    # Удаляем лишние пробелы
    s = ' '.join(s.split())

    if max_length and len(s) > max_length:
        s = s[:max_length].rsplit(' ', 1)[0] + '...'

    return s


def generate_unique_filename(original_filename: str) -> str:
    """
    Генерация уникального имени файла
    """
    import uuid
    from pathlib import Path

    path = Path(original_filename)
    extension = path.suffix
    name = path.stem

    return f"{name}_{uuid.uuid4().hex[:8]}{extension}"


class Timer:
    """
    Контекст менеджер для замера времени выполнения
    """

    def __init__(self, description: str = "Operation"):
        self.description = description
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None

    def __enter__(self) -> 'Timer':
        import time
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        import time
        self.end_time = time.time()
        duration = self.end_time - self.start_time
        logger.info(f"{self.description} took {duration:.2f} seconds")

    @property
    def elapsed(self) -> float:
        """Возвращает прошедшее время"""
        import time
        if self.start_time is None:
            return 0.0
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time


class RateLimiter:
    """
    Простой rate limiter
    """

    def __init__(self, max_calls: int, period: float):
        self.max_calls = max_calls
        self.period = period
        self.calls: List[float] = []

    def is_allowed(self) -> bool:
        import time
        now = time.time()

        # Удаляем старые вызовы
        self.calls = [call_time for call_time in self.calls if now - call_time < self.period]

        if len(self.calls) >= self.max_calls:
            return False

        self.calls.append(now)
        return True

    def wait_time(self) -> float:
        """Возвращает время ожидания до следующего разрешенного вызова"""
        if not self.calls:
            return 0.0

        import time
        oldest_call = min(self.calls)
        return max(0.0, self.period - (time.time() - oldest_call))


def cache_result(ttl: float = 300.0):
    """
    Декоратор для кэширования результатов функций
    """
    cache: Dict[str, tuple[Any, float]] = {}

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            import time

            # Создаем ключ кэша
            cache_key = f"{func.__name__}:{hash(str(args) + str(sorted(kwargs.items())))}"

            # Проверяем кэш
            if cache_key in cache:
                result, timestamp = cache[cache_key]
                if time.time() - timestamp < ttl:
                    return result

            # Выполняем функцию
            result = func(*args, **kwargs)

            # Сохраняем в кэш
            cache[cache_key] = (result, time.time())

            return result

        return wrapper

    return decorator


def validate_email(email: str) -> bool:
    """
    Валидация email адреса
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def format_file_size(size_bytes: int) -> str:
    """
    Форматирование размера файла в человекочитаемый формат
    """
    if size_bytes == 0:
        return "0B"

    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1

    return f"{size_bytes:.1f}{size_names[i]}"