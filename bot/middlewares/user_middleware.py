"""Middleware для обработки пользователей"""
import logging
from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from bot.services.api_client import BookAPIClient

logger = logging.getLogger(__name__)


class UserMiddleware(BaseMiddleware):
    """Middleware для добавления API клиента в контекст"""

    def __init__(self, api_client: BookAPIClient):
        self.api_client = api_client

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        # Добавляем API клиент в данные
        data['api_client'] = self.api_client

        # Добавляем API клиент в bot для доступа из хендлеров
        event.bot["api_client"] = self.api_client

        # Логируем активность пользователя
        user_id = event.from_user.id
        username = event.from_user.username or event.from_user.full_name

        if isinstance(event, Message):
            logger.info(f"Message from {username} (ID: {user_id}): {event.text[:50]}...")
        elif isinstance(event, CallbackQuery):
            logger.info(f"Callback from {username} (ID: {user_id}): {event.data}")

        return await handler(event, data)