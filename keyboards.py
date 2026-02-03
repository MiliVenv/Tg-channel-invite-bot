from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_admin_keyboard():
    """Клавиатура админ-панели"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Список сообщений")],
            [KeyboardButton(text="➕ Добавить сообщение")],
            [KeyboardButton(text="⭐ Выбранное сообщение")],
            [KeyboardButton(text="📊 Статистика")]
        ],
        resize_keyboard=True
    )


def get_back_keyboard():
    """Кнопка назад"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="◀️ Назад")]],
        resize_keyboard=True
    )


def get_cancel_keyboard():
    """Клавиатура отмены"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True
    )


def get_messages_list_keyboard(messages, selected_message_id=None):
    """Список сообщений с inline кнопками"""
    builder = InlineKeyboardBuilder()

    for msg in messages:
        if msg['id'] == selected_message_id:
            builder.button(
                text=f"⭐ {msg['name']} (ВЫБРАНО)",
                callback_data=f"view_{msg['id']}"
            )
        else:
            builder.button(
                text=f"📝 {msg['name']}",
                callback_data=f"view_{msg['id']}"
            )

    builder.button(text="◀️ Назад", callback_data="back_to_admin")
    builder.adjust(1)
    return builder.as_markup()


def get_message_actions_keyboard(message_id, is_selected=False):
    """Действия с сообщением"""
    builder = InlineKeyboardBuilder()

    if not is_selected:
        builder.button(text="⭐ Выбрать для отправки", callback_data=f"select_{message_id}")

    builder.button(text="✏️ Изменить текст", callback_data=f"edit_{message_id}")
    builder.button(text="⏱️ Изменить задержку", callback_data=f"delay_{message_id}")
    builder.button(text="❌ Удалить", callback_data=f"delete_{message_id}")
    builder.button(text="◀️ Назад к списку", callback_data="back_to_list")

    builder.adjust(1)
    return builder.as_markup()


def get_confirm_delete_keyboard(message_id):
    """Подтверждение удаления"""
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Да, удалить", callback_data=f"confirm_delete_{message_id}")
    builder.button(text="❌ Нет, отменить", callback_data=f"cancel_delete_{message_id}")
    builder.adjust(2)
    return builder.as_markup()