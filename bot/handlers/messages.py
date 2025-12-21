"""Обработчики текстовых сообщений"""
import logging
from aiogram import F, types
from aiogram.fsm.context import FSMContext

from bot.handlers.commands import BookSearchState
from bot.keyboard import search_kb, main_kb
from bot.messages import msg

logger = logging.getLogger(__name__)
router = types.Router()


@router.message(F.text, BookSearchState.searching)
async def process_search(message: types.Message, state: FSMContext):
    """Обработка поискового запроса"""
    query = message.text.strip()
    if not query:
        await message.answer(
            "Пожалуйста, введите название книги или автора",
            reply_markup=search_kb.cancel_search()
        )
        return

    api_client = message.bot.get("api_client")
    if not api_client:
        await message.answer("Ошибка: API клиент не инициализирован")
        await state.clear()
        return

    try:
        # Показываем сообщение о поиске
        await message.answer("🔍 Ищу книги...")

        # Ищем книги
        books = await api_client.search_books(query)
        await state.clear()

        if books:
            text = f"📚 <b>Найдено книг:</b> {len(books)}\n\n"
            await message.answer(
                text,
                reply_markup=search_kb.books_keyboard(books[:5]),
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "😔 Книги по вашему запросу не найдены. Попробуйте другой запрос.",
                reply_markup=main_kb.main_menu()
            )
    except Exception as e:
        logger.error(f"Ошибка при поиске книг: {e}")
        await message.answer(
            "Произошла ошибка при поиске. Попробуйте позже.",
            reply_markup=main_kb.main_menu()
        )
        await state.clear()


@router.message(F.text == "🔍 Поиск книг")
async def search_books(message: types.Message, state: FSMContext):
    """Кнопка поиска книг"""
    await state.set_state(BookSearchState.searching)
    await message.answer(
        msg.SEARCH_PROMPT,
        reply_markup=search_kb.cancel_search()
    )


@router.message(F.text == "🔥 Популярные")
async def popular_books(message: types.Message):
    """Кнопка популярных книг"""
    api_client = message.bot.get("api_client")
    if not api_client:
        await message.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        await message.answer("🔍 Ищу популярные книги...")
        popular_books = await api_client.get_popular_books()
        if popular_books:
            text = f"🔥 <b>Популярные книги:</b>\n\n"
            await message.answer(
                text,
                reply_markup=search_kb.books_keyboard(popular_books[:5]),
                parse_mode="HTML"
            )
        else:
            await message.answer("Не удалось получить популярные книги")
    except Exception as e:
        logger.error(f"Ошибка при получении популярных книг: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")


@router.message(F.text == "💡 Рекомендации")
async def recommendations(message: types.Message):
    """Кнопка рекомендаций"""
    api_client = message.bot.get("api_client")
    if not api_client:
        await message.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        await message.answer("🤖 Подбираю рекомендации для вас...")
        recommendations = await api_client.get_recommendations(message.from_user.id)
        if recommendations:
            text = f"💡 <b>Рекомендации для вас:</b>\n\n"
            await message.answer(
                text,
                reply_markup=search_kb.books_keyboard(recommendations[:5]),
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "Не удалось получить рекомендации. Оцените несколько книг, чтобы я мог предложить что-то интересное."
            )
    except Exception as e:
        logger.error(f"Ошибка при получении рекомендаций: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")


@router.message(F.text == "❤️ Избранное")
async def favorites(message: types.Message):
    """Кнопка избранного"""
    api_client = message.bot.get("api_client")
    if not api_client:
        await message.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        favorites = await api_client.get_favorites(message.from_user.id)
        if favorites:
            text = f"❤️ <b>Ваши избранные книги:</b>\n\n"
            await message.answer(
                text,
                reply_markup=search_kb.books_keyboard(favorites[:5]),
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "У вас пока нет избранных книг. Добавьте их через поиск!",
                reply_markup=main_kb.main_menu()
            )
    except Exception as e:
        logger.error(f"Ошибка при получении избранных книг: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")


@router.message(F.text)
async def unknown_message(message: types.Message):
    """Обработка неизвестных сообщений"""
    await message.answer(
        "Я вас не понимаю. Используйте меню кнопок или команды /help",
        reply_markup=main_kb.main_menu()
    )