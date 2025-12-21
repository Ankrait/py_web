"""Обработчики callback queries"""
import logging
from aiogram import F, types
from aiogram.fsm.context import FSMContext
from aiogram.filters import CallbackData

from bot.keyboard import book_detail_kb, main_kb
from bot.messages import msg
from bot.services.api_client import BookAPIClient

logger = logging.getLogger(__name__)
router = types.Router()


class BookCallback(CallbackData, prefix="book"):
    """Callback для действий с книгами"""
    action: str
    book_id: int


@router.callback_query(BookCallback.filter(F.action == "detail"))
async def show_book_detail(callback: types.CallbackQuery, callback_data: BookCallback):
    """Показать детальную информацию о книге"""
    api_client: BookAPIClient = callback.bot.get("api_client")
    if not api_client:
        await callback.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        book = await api_client.get_book(callback_data.book_id)
        if book:
            text = msg.BOOK_DETAIL_MSG.format(
                title=book['title'],
                authors=book['authors_list'],
                rating=book['average_rating'],
                description=book['description'][:200] + "..." if len(book['description']) > 200 else book['description']
            )
            await callback.message.edit_text(
                text,
                reply_markup=book_detail_kb.book_actions(callback_data.book_id),
                parse_mode="HTML"
            )
        else:
            await callback.answer("Книга не найдена")
    except Exception as e:
        logger.error(f"Ошибка при получении деталей книги: {e}")
        await callback.answer("Произошла ошибка")


@router.callback_query(BookCallback.filter(F.action == "favorite"))
async def toggle_favorite(callback: types.CallbackQuery, callback_data: BookCallback):
    """Добавить/удалить книгу из избранного"""
    api_client: BookAPIClient = callback.bot.get("api_client")
    if not api_client:
        await callback.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        result = await api_client.toggle_favorite(
            user_id=callback.from_user.id,
            book_id=callback_data.book_id
        )
        if result['status'] == 'added':
            await callback.answer("✅ Добавлено в избранное")
        else:
            await callback.answer("❌ Удалено из избранного")
    except Exception as e:
        logger.error(f"Ошибка при добавлении в избранное: {e}")
        await callback.answer("Произошла ошибка")


@router.callback_query(BookCallback.filter(F.action == "reviews"))
async def show_reviews(callback: types.CallbackQuery, callback_data: BookCallback):
    """Показать отзывы на книгу"""
    api_client: BookAPIClient = callback.bot.get("api_client")
    if not api_client:
        await callback.answer("Ошибка: API клиент не инициализирован")
        return

    try:
        reviews = await api_client.get_book_reviews(callback_data.book_id)
        if reviews:
            text = "📝 <b>Отзывы на книгу:</b>\n\n"
            for review in reviews[:3]:  # Показываем первые 3 отзыва
                rating = "⭐" * review['rating']
                text += f"{rating} ({review['rating']}/5)\n"
                if review['text']:
                    text += f"<i>{review['text'][:100]}...</i>\n"
                text += f"— {review['user']['username']}\n\n"

            await callback.message.edit_text(
                text,
                reply_markup=book_detail_kb.back_to_book(callback_data.book_id),
                parse_mode="HTML"
            )
        else:
            await callback.answer("Пока нет отзывов на эту книгу")
    except Exception as e:
        logger.error(f"Ошибка при получении отзывов: {e}")
        await callback.answer("Произошла ошибка")


@router.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    """Вернуться в главное меню"""
    await callback.message.edit_text(
        msg.MAIN_MENU_MSG,
        reply_markup=main_kb.main_menu(),
        parse_mode="HTML"
    )


@router.callback_query(F.data == "cancel_search")
async def cancel_search(callback: types.CallbackQuery, state: FSMContext):
    """Отменить поиск"""
    await state.clear()
    await callback.message.edit_text(
        "Поиск отменен",
        reply_markup=main_kb.main_menu()
    )