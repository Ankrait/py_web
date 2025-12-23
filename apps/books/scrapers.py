"""
Скраперы для получения информации о книгах из внешних источников
"""
import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional, List
import logging
from datetime import datetime
import json
import re

logger = logging.getLogger(__name__)


class BookScraper:
    """Базовый класс для скраперов книг"""

    def __init__(self, user_agent: str = None):
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/91.0.4472.124 Safari/537.36"
        )
        self.headers = {'User-Agent': self.user_agent}
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def search_by_isbn(self, isbn: str) -> Optional[Dict]:
        """Поиск книги по ISBN (заглушка)"""
        raise NotImplementedError


class OpenLibraryScraper(BookScraper):
    """Скрапер для Open Library API"""

    BASE_URL = "https://openlibrary.org"

    def search_by_isbn(self, isbn: str) -> Optional[Dict]:
        """Поиск книги по ISBN через Open Library API"""
        try:
            # Очищаем ISBN от дефисов и пробелов
            clean_isbn = re.sub(r'[-\s]', '', isbn)

            # Ищем по ISBN
            url = f"{self.BASE_URL}/isbn/{clean_isbn}.json"
            response = self.session.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()

                # Если ISBN найден
                if 'title' in data:
                    return self._parse_openlibrary_data(data)

            # Если не найдено, пробуем поиск по ISBN в общем поиске
            search_url = f"{self.BASE_URL}/search.json?q=isbn:{clean_isbn}"
            search_response = self.session.get(search_url, timeout=10)

            if search_response.status_code == 200:
                search_data = search_response.json()
                if search_data.get('docs'):
                    # Берем первую книгу
                    book_key = search_data['docs'][0].get('key')
                    if book_key:
                        book_url = f"{self.BASE_URL}{book_key}.json"
                        book_response = self.session.get(book_url, timeout=10)
                        if book_response.status_code == 200:
                            book_data = book_response.json()
                            return self._parse_openlibrary_data(book_data)

            return None

        except Exception as e:
            logger.error(f"Error searching Open Library for ISBN {isbn}: {e}")
            return None

    def _parse_openlibrary_data(self, data) -> Dict:
        """Парсинг данных Open Library"""
        # Проверяем, что data является словарем
        if not isinstance(data, dict):
            logger.warning(
                f"Expected dict, got {type(data)} for Open Library data")
            return {}

        result = {
            'title': data.get('title', ''),
            'description': data.get('description', {}).get('value', '') if data.get('description') and isinstance(data.get('description'), dict) else (data.get('description', '') if isinstance(data.get('description'), str) else ''),
            'isbn': data.get('isbn_13', [None])[0] or data.get('isbn_10', [None])[0],
            'publication_date': self._extract_date(data),
            'publisher': self._extract_publishers(data),
            'pages_count': self._extract_pages(data),
            'language': self._extract_language(data),
            'authors': self._extract_authors(data),
            'cover': self._extract_cover(data),
            'subjects': data.get('subjects', []),
            'source': 'openlibrary'
        }

        # Очищаем None значения
        return {k: v for k, v in result.items() if v}

    def _extract_date(self, data: Dict) -> Optional[str]:
        """Извлечение даты публикации"""
        if 'publish_date' in data:
            return str(data['publish_date'])
        elif 'first_publish_date' in data:
            return str(data['first_publish_date'])
        return None

    def _extract_publishers(self, data: Dict) -> Optional[str]:
        """Извлечение издателей"""
        publishers = data.get('publishers', [])
        if isinstance(publishers, list) and publishers:
            publisher = publishers[0]
            return str(publisher) if publisher else None
        return None

    def _extract_pages(self, data: Dict) -> Optional[int]:
        """Извлечение количества страниц"""
        if 'number_of_pages' in data:
            try:
                return int(data['number_of_pages'])
            except (ValueError, TypeError):
                return None
        return None

    def _extract_language(self, data: Dict) -> Optional[str]:
        """Извлечение языка"""
        languages = data.get('languages', [])
        if isinstance(languages, list) and languages and isinstance(languages[0], dict) and 'key' in languages[0]:
            lang_key = languages[0]['key'].split('/')[-1]
            # Конвертируем языковые коды
            lang_map = {
                'eng': 'en',
                'rus': 'ru',
                'spa': 'es',
                'fre': 'fr',
                'ger': 'de'
            }
            return lang_map.get(lang_key, lang_key)
        return None

    def _extract_authors(self, data: Dict) -> List[str]:
        """Извлечение авторов"""
        authors = []

        if 'authors' in data and isinstance(data['authors'], list):
            for author_data in data['authors']:
                if isinstance(author_data, dict):
                    if 'name' in author_data:
                        authors.append(str(author_data['name']))
                    elif 'key' in author_data:
                        # Иногда авторы без имени, только с ключом
                        author_key = author_data['key'].split('/')[-1]
                        authors.append(author_key.replace('_', ' ').title())

        return authors

    def _extract_cover(self, data: Dict) -> Optional[str]:
        """Извлечение URL обложки"""
        if 'covers' in data and isinstance(data['covers'], list) and data['covers']:
            cover_id = data['covers'][0]
            if cover_id:
                # M - средний размер обложки
                return f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"

        # Альтернативный способ через OLID
        if 'cover_edition_key' in data:
            olid = data['cover_edition_key']
            return f"https://covers.openlibrary.org/b/olid/{olid}-M.jpg"

        return None


class GoogleBooksScraper(BookScraper):
    """Скрапер для Google Books API"""

    BASE_URL = "https://www.googleapis.com/books/v1/volumes"

    def search_by_isbn(self, isbn: str) -> Optional[Dict]:
        """Поиск книги по ISBN через Google Books API"""
        try:
            # Очищаем ISBN
            clean_isbn = re.sub(r'[-\s]', '', isbn)

            params = {
                'q': f'isbn:{clean_isbn}',
                'maxResults': 1
            }

            response = self.session.get(
                self.BASE_URL, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()

                if data.get('items'):
                    book_data = data['items'][0]['volumeInfo']
                    return self._parse_google_books_data(book_data)

            return None

        except Exception as e:
            logger.error(f"Error searching Google Books for ISBN {isbn}: {e}")
            return None

    def _parse_google_books_data(self, data: Dict) -> Dict:
        """Парсинг данных Google Books"""
        result = {
            'title': data.get('title', ''),
            'description': data.get('description', ''),
            'isbn': self._extract_isbn(data),
            'publication_date': data.get('publishedDate', ''),
            'publisher': data.get('publisher', ''),
            'pages_count': data.get('pageCount'),
            'language': data.get('language', ''),
            'authors': data.get('authors', []),
            'cover': self._extract_cover(data),
            'categories': data.get('categories', []),
            'average_rating': data.get('averageRating'),
            'source': 'google_books'
        }

        # Очищаем None значения
        return {k: v for k, v in result.items() if v}

    def _extract_isbn(self, data: Dict) -> Optional[str]:
        """Извлечение ISBN из идентификаторов"""
        identifiers = data.get('industryIdentifiers', [])
        for identifier in identifiers:
            if identifier.get('type') in ['ISBN_13', 'ISBN_10']:
                return identifier.get('identifier')
        return None

    def _extract_cover(self, data: Dict) -> Optional[str]:
        """Извлечение URL обложки"""
        if 'imageLinks' in data:
            return data['imageLinks'].get('medium') or data['imageLinks'].get('thumbnail')
        return None


def search_book_by_isbn(isbn: str) -> Optional[Dict]:
    """
    Поиск книги по ISBN в нескольких источниках

    Args:
        isbn: ISBN книги

    Returns:
        Словарь с информацией о книге или None
    """
    # Очищаем ISBN
    clean_isbn = re.sub(r'[^0-9Xx]', '', isbn)
    if not clean_isbn or len(clean_isbn) not in [10, 13]:
        return None

    # Пробуем разные источники
    scrapers = [
        OpenLibraryScraper(),
        GoogleBooksScraper(),
    ]

    for scraper in scrapers:
        try:
            logger.info(f"Trying {scraper.__class__.__name__} for ISBN {isbn}")
            result = scraper.search_by_isbn(clean_isbn)
            if result:
                logger.info(f"Found book via {scraper.__class__.__name__}")
                return result
        except Exception as e:
            logger.error(f"Error with {scraper.__class__.__name__}: {e}")
            continue

    logger.warning(f"Book not found for ISBN {isbn}")
    return None


def search_books_by_title(title: str, author: str = None, max_results: int = 5) -> List[Dict]:
    """
    Поиск книг через JSON API + детали для каждой книги

    Args:
        title: Название книги
        author: Автор книги (опционально)
        max_results: Максимальное количество результатов

    Returns:
        Список словарей с информацией о книгах
    """
    results = []
    query = f"{title} {author}" if author else title

    try:
        # Поиск через JSON API
        url = "https://openlibrary.org/search.json"
        params = {'q': query, 'limit': max_results, 'mode': 'everything'}
        resp = requests.get(url, params=params, timeout=15)

        if resp.status_code != 200:
            return results

        data = resp.json()
        docs = data.get('docs', [])

        for doc in docs:
            try:
                book_key = doc.get('key', '')
                if not book_key:
                    continue

                # Получаем детали через API
                description, cover, isbn, pages, lang = _fetch_book_details(book_key)

                results.append({
                    'title': doc.get('title', ''),
                    'authors': doc.get('author_name', []),
                    'description': description,
                    'cover': cover,
                    'isbn': isbn or (doc.get('isbn', [None])[0] if doc.get('isbn') else None),
                    'pages_count': pages,
                    'language': lang,
                    'source': 'openlibrary',
                    'external_url': f"https://openlibrary.org{book_key}"
                })

            except Exception as e:
                logger.error(f"Error parsing book: {e}")
                continue

    except Exception as e:
        logger.error(f"Error searching Open Library: {e}")

    return results


def _fetch_book_details(book_key: str) -> tuple:
    """Получает описание и обложку через API"""
    try:
        resp = requests.get(f"https://openlibrary.org{book_key}.json", timeout=5)
        if resp.status_code != 200:
            return '', None, None, None, 'en'

        data = resp.json()

        # Описание
        desc = ''
        if 'description' in data:
            desc = (data['description'].get('value', '')[:1000]
                    if isinstance(data['description'], dict)
                    else str(data['description'])[:1000])

        # Обложка
        cover = None
        if data.get('covers'):
            cover = f"https://covers.openlibrary.org/b/id/{data['covers'][0]}-M.jpg"

        # ISBN
        isbn = (data.get('isbn_13', [None])[0] or data.get('isbn_10', [None])[0])

        # Страницы
        pages = data.get('number_of_pages')

        # Язык
        lang = 'en'
        if data.get('languages'):
            try:
                lang_key = data['languages'][0]['key'].split('/')[-1]
                lang_map = {'eng': 'en', 'rus': 'ru', 'spa': 'es', 'fre': 'fr', 'ger': 'de'}
                lang = lang_map.get(lang_key, 'en')
            except (KeyError, IndexError):
                pass

        return desc, cover, isbn, pages, lang

    except Exception as e:
        logger.error(f"Error fetching details for {book_key}: {e}")
        return '', None, None, None, 'en'


def save_book_from_external_data(book_data: Dict) -> Optional[object]:
    """
    Сохраняет книгу из внешних источников в базу данных.

    Args:
        book_data: Словарь с данными книги из внешнего источника

    Returns:
        Созданный объект Book или None при ошибке
    """
    from apps.books.models import Book, Author
    import logging
    import re
    logger = logging.getLogger(__name__)

    def clean_text(text: str) -> str:
        """Очищает текст от Unicode escape последовательностей"""
        if not text:
            return ''
        # Декодируем Unicode escape последовательности
        try:
            # Заменяем \uXXXX на соответствующие символы
            text = text.encode().decode('unicode_escape')
        except (UnicodeDecodeError, AttributeError):
            pass
        # Удаляем управляющие символы кроме \n и \t
        text = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', text)
        # Заменяем множественные пробелы и переводы строк
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    try:
        # Проверяем, существует ли книга с таким ISBN
        isbn_value = book_data.get('isbn')
        if isbn_value and isbn_value.strip():
            isbn_value = isbn_value.strip()
            existing_book = Book.objects.filter(isbn=isbn_value).first()
            if existing_book:
                logger.info(f"Книга с ISBN {isbn_value} уже существует")
                return existing_book

        # Создаём книгу
        book = Book()

        # Основные поля с очисткой текста
        book.title = clean_text(book_data.get('title', ''))[:500]
        book.description = clean_text(book_data.get('description', ''))
        book.isbn = isbn_value.strip() if isbn_value and isbn_value.strip() else None
        book.publisher = clean_text(book_data.get('publisher', ''))[:200]
        book.pages_count = book_data.get('pages_count')

        # Дата публикации - парсим из строки
        publication_date = book_data.get('publication_date')
        if publication_date:
            from datetime import datetime
            try:
                # Пытаемся распарсить дату в разных форматах
                for fmt in ['%Y-%m-%d', '%Y', '%Y-%m-%dT%H:%M:%S']:
                    try:
                        book.publication_date = datetime.strptime(
                            publication_date, fmt).date()
                        break
                    except (ValueError, TypeError):
                        continue
            except Exception as e:
                logger.warning(
                    f"Не удалось распарсить дату {publication_date}: {e}")

        # Язык
        language = book_data.get('language', '')
        if language:
            # Проверяем, что язык есть в LANGUAGE_CHOICES
            valid_languages = [lang[0] for lang in Book.LANGUAGE_CHOICES]
            if language in valid_languages:
                book.language = language
            else:
                book.language = 'ru'  # Default

        # Обложка - сохраняем URL
        cover_url = book_data.get('cover')
        if cover_url:
            book.cover_url = cover_url[:500]  # Обрезаем до максимальной длины

        # Сохраняем книгу
        book.save()

        # Добавляем авторов
        authors_list = book_data.get('authors', [])
        if authors_list:
            for author_name in authors_list:
                if isinstance(author_name, str):
                    # Очищаем имя автора
                    clean_name = clean_text(author_name)[:200]
                    if clean_name:
                        # Ищем или создаём автора
                        author, _ = Author.objects.get_or_create(
                            name=clean_name,
                            defaults={'biography': ''}
                        )
                        book.authors.add(author)

        # Добавляем жанры (если есть)
        subjects = book_data.get('subjects', [])
        if subjects:
            from apps.books.models import Genre
            for subject_name in subjects[:5]:  # Максимум 5 жанров
                if isinstance(subject_name, str):
                    # Очищаем название жанра
                    clean_subject = clean_text(subject_name)
                    if clean_subject and len(clean_subject) < 100:
                        slug = clean_subject.lower().replace(' ', '-')[:100]
                        genre, _ = Genre.objects.get_or_create(
                            name=clean_subject[:100],
                            defaults={'description': '', 'slug': slug}
                        )
                        book.genres.add(genre)

        logger.info(f"Книга '{book.title}' успешно сохранена с ID={book.id}")
        return book

    except Exception as e:
        logger.error(f"Ошибка при сохранении книги из внешних источников: {e}")
        return None


if __name__ == "__main__":
    # Тестовый пример
    import sys

    if len(sys.argv) > 1:
        isbn = sys.argv[1]
        book = search_book_by_isbn(isbn)
        if book:
            print(json.dumps(book, indent=2, ensure_ascii=False))
        else:
            print(f"Книга с ISBN {isbn} не найдена")
