"""Основной файл для запуска Telegram бота"""
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from decouple import config

from bot.handlers import commands, callbacks, messages
from bot.services.api_client import BookAPIClient
from bot.middlewares import UserMiddleware

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Основная функция для запуска бота"""
    try:
        # Инициализация бота
        bot = Bot(token=config('TELEGRAM_BOT_TOKEN'))
        storage = MemoryStorage()
        dp = Dispatcher(storage=storage)

        # Инициализация API клиента
        api_client = BookAPIClient(
            base_url="http://localhost:8000/api",
            token=config('API_TOKEN', default='')
        )

        # Регистрация middleware
        dp.message.middleware(UserMiddleware(api_client))
        dp.callback_query.middleware(UserMiddleware(api_client))

        # Регистрация хендлеров
        dp.include_router(commands.router)
        dp.include_router(callbacks.router)
        dp.include_router(messages.router)

        # Запуск поллинга
        logger.info("Запуск Telegram бота...")
        await dp.start_polling(bot)

    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
        raise


if __name__ == '__main__':
    asyncio.run(main())