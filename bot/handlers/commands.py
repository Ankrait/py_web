"""Обработчики команд"""
import logging
from aiogram import F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from bot.keyboard import main_kb, search_kb
from bot.messages import msg

logger = logging.getLogger(__name__)
router = types.Router()


class BookSearchState(StatesGroup):
    """Состояния для поиска книг"""
    searching = State()


@router.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    user_name = message.from_user.first_name
    await message.answer(
        msg.START_MSG.format(name=user_name),
        reply_markup=main_kb.main_menu(),
        parse_mode="HTML"
    )


@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Обработчик команды /help"""
    await message.answer(msg.HELP_MSG, parse_mode="HTML")


@router.message(Command("search"))
async def cmd_search(message: types.Message, state: FSMContext):
    """Обработчик команды /search"""
    await state.set_state(BookSearchState.searching)
    await message.answer(
        msg.SEARCH_PROMPT,
        reply_markup=search_kb.cancel_search()
    )


@router.message(Command("popular"))
async def cmd_popular(message: types.Message):
    """Обработчик команды /popular"""
    api_client = message.bot.get("api_client")
    if not api_client:
        await message.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        popular_books = await api_client.get_popular_books()
        if popular_books:
            await message.answer(
                msg.POPULAR_BOOKS_MSG,
                reply_markup=search_kb.books_keyboard(popular_books[:5]),
                parse_mode="HTML"
            )
        else:
            await message.answer("Не удалось получить популярные книги")
    except Exception as e:
        logger.error(f"Ошибка при получении популярных книг: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")


@router.message(Command("recommendations"))
async def cmd_recommendations(message: types.Message):
    """Обработчик команды /recommendations"""
    api_client = message.bot.get("api_client")
    if not api_client:
        await message.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        recommendations = await api_client.get_recommendations(message.from_user.id)
        if recommendations:
            await message.answer(
                msg.RECOMMENDATIONS_MSG,
                reply_markup=search_kb.books_keyboard(recommendations[:5]),
                parse_mode="HTML"
            )
        else:
            await message.answer(
                "Не удалось получить рекомендации. Попробуйте оценить несколько книг."
            )
    except Exception as e:
        logger.error(f"Ошибка при получении рекомендаций: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")


@router.message(Command("favorites"))
async def cmd_favorites(message: types.Message):
    """Обработчик команды /favorites"""
    api_client = message.bot.get("api_client")
    if not api_client:
        await message.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        favorites = await api_client.get_favorites(message.from_user.id)
        if favorites:
            await message.answer(
                msg.FAVORITES_MSG,
                reply_markup=search_kb.books_keyboard(favorites[:5]),
                parse_mode="HTML"
            )
        else:
            await message.answer("У вас пока нет избранных книг")
    except Exception as e:
        logger.error(f"Ошибка при получении избранных книг: {e}")
        await message.answer("Произошла ошибка. Попробуйте позже.")


@router.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    """Обработчик команды /cancel"""
    current_state = await state.get_state()
    if current_state is not None:
        await state.clear()
        await message.answer(
            "Действие отменено",
            reply_markup=main_kb.main_menu()
        )
    else:
        await message.answer(
            "Нечего отменять",
            reply_markup=main_kb.main_menu()
        )