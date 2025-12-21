"""Клавиатуры для Telegram бота"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.handlers.callbacks import BookCallback


class MainKeyboard:
    """Главное меню"""

    @staticmethod
    def main_menu():
        """Главное меню бота"""
        buttons = [
            [KeyboardButton(text="🔍 Поиск книг")],
            [KeyboardButton(text="🔥 Популярные")],
            [KeyboardButton(text="💡 Рекомендации")],
            [KeyboardButton(text="❤️ Избранное")]
        ]
        keyboard = ReplyKeyboardMarkup(
            keyboard=buttons,
            resize_keyboard=True,
            input_field_placeholder="Выберите действие..."
        )
        return keyboard


class SearchKeyboard:
    """Клавиатуры для поиска"""

    @staticmethod
    def cancel_search():
        """Кнопка отмены поиска"""
        button = KeyboardButton(text="❌ Отмена")
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[button]],
            resize_keyboard=True
        )
        return keyboard

    @staticmethod
    def books_keyboard(books):
        """Клавиатура со списком книг"""
        builder = InlineKeyboardBuilder()
        for book in books:
            title = book.get('title', 'Без названия')
            authors = book.get('authors_list', '')
            text = f"{title}"
            if authors:
                text += f"\n({authors})"
            builder.row(
                InlineKeyboardButton(
                    text=text[:40] + "..." if len(text) > 40 else text,
                    callback_data=BookCallback(action="detail", book_id=book['id']).pack()
                )
            )
        return builder.as_markup()


class BookDetailKeyboard:
    """Клавиатуры для детальной информации о книге"""

    @staticmethod
    def book_actions(book_id):
        """Кнопки действий с книгой"""
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text="❤️ В избранное",
                callback_data=BookCallback(action="favorite", book_id=book_id).pack()
            )
        ).row(
            InlineKeyboardButton(
                text="📝 Отзывы",
                callback_data=BookCallback(action="reviews", book_id=book_id).pack()
            )
        ).row(
            InlineKeyboardButton(
                text="⬅️ Назад к списку",
                callback_data="main_menu"
            )
        )
        return builder.as_markup()

    @staticmethod
    def back_to_book(book_id):
        """Кнопка возврата к книге"""
        button = InlineKeyboardButton(
            text="⬅️ Назад к книге",
            callback_data=BookCallback(action="detail", book_id=book_id).pack()
        )
        return InlineKeyboardMarkup(inline_keyboard=[[button]])


# Создаем экземпляры классов
main_kb = MainKeyboard()
search_kb = SearchKeyboard()
book_detail_kb = BookDetailKeyboard()