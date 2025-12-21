"""Клиент для взаимодействия с API"""
import aiohttp
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class BookAPIClient:
    """Клиент для API сервиса книг"""

    def __init__(self, base_url: str, token: str = None):
        self.base_url = base_url.rstrip('/')
        self.token = token
        self.session: Optional[aiohttp.ClientSession] = None

    async def _ensure_session(self):
        """Создание сессии если ее нет"""
        if self.session is None or self.session.closed:
            headers = {}
            if self.token:
                headers['Authorization'] = f'Token {self.token}'
            self.session = aiohttp.ClientSession(
                base_url=self.base_url,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=30)
            )

    async def close(self):
        """Закрытие сессии"""
        if self.session and not self.session.closed:
            await self.session.close()

    async def _request(self, method: str, endpoint: str, **kwargs) -> Optional[Dict]:
        """Выполнение запроса к API"""
        await self._ensure_session()
        url = f"{self.base_url}{endpoint}"

        try:
            async with self.session.request(method, url, **kwargs) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    logger.error(f"API error: {response.status} - {await response.text()}")
                    return None
        except Exception as e:
            logger.error(f"Request error: {e}")
            return None

    async def search_books(self, query: str) -> List[Dict]:
        """Поиск книг"""
        params = {'query': query}
        result = await self._request('GET', '/books/search/', params=params)
        return result.get('results', []) if result else []

    async def get_book(self, book_id: int) -> Optional[Dict]:
        """Получить информацию о книге"""
        result = await self._request('GET', f'/books/{book_id}/')
        return result

    async def get_popular_books(self) -> List[Dict]:
        """Получить популярные книги"""
        result = await self._request('GET', '/books/popular/')
        return result if isinstance(result, list) else []

    async def get_new_books(self) -> List[Dict]:
        """Получить новые книги"""
        result = await self._request('GET', '/books/new/')
        return result if isinstance(result, list) else []

    async def get_recommendations(self, user_id: int) -> List[Dict]:
        """Получить рекомендации для пользователя"""
        params = {'user_id': user_id}
        result = await self._request('GET', '/books/recommendations/', params=params)
        return result.get('results', []) if result else []

    async def get_favorites(self, user_id: int) -> List[Dict]:
        """Получить избранные книги пользователя"""
        params = {'user': user_id}
        result = await self._request('GET', '/favorites/', params=params)
        return result.get('results', []) if result else []

    async def toggle_favorite(self, user_id: int, book_id: int) -> Dict:
        """Добавить/удалить книгу из избранного"""
        # Сначала проверим, есть ли книга в избранном
        params = {'user': user_id, 'book': book_id}
        favorites = await self._request('GET', '/favorites/', params=params)

        if favorites and favorites.get('results'):
            # Удаляем из избранного
            result = await self._request('DELETE', f'/favorites/{favorites["results"][0]["id"]}/')
            return {'status': 'removed'}
        else:
            # Добавляем в избранное
            data = {'user': user_id, 'book': book_id}
            result = await self._request('POST', '/favorites/', json=data)
            return {'status': 'added'}

    async def get_book_reviews(self, book_id: int) -> List[Dict]:
        """Получить отзывы на книгу"""
        result = await self._request('GET', f'/books/{book_id}/reviews/')
        return result if isinstance(result, list) else []