from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from config import config
from database import db
from keyboards import (
    get_admin_keyboard, get_back_keyboard, get_cancel_keyboard,
    get_messages_list_keyboard, get_message_actions_keyboard, get_confirm_delete_keyboard
)
from states import AddMessageStates, EditMessageStates

router = Router()


def is_admin(user_id: int) -> bool:

    return user_id in config.ADMIN_IDS



@router.message(Command("admin"))
async def admin_command(message: Message):

    if not is_admin(message.from_user.id):
        await message.answer("⛔ У вас нет доступа к админ-панели")
        return

    await message.answer(
        "👨‍💻 <b>Админ-панель управления ботом</b>\n\n"
        "Выберите действие:",
        parse_mode="HTML",
        reply_markup=get_admin_keyboard()
    )


@router.message(F.text == "◀️ Назад")
async def back_command(message: Message):

    if not is_admin(message.from_user.id):
        return

    await message.answer(
        "Выберите действие:",
        reply_markup=get_admin_keyboard()
    )


@router.message(F.text == "❌ Отмена")
async def cancel_command(message: Message, state: FSMContext):

    if not is_admin(message.from_user.id):
        return

    await state.clear()
    await message.answer(
        "❌ Действие отменено",
        reply_markup=get_admin_keyboard()
    )



@router.message(F.text == "⭐ Выбранное сообщение")
async def show_selected_message(message: Message):

    if not is_admin(message.from_user.id):
        return

    selected_message = db.get_selected_message()

    if not selected_message:
        await message.answer(
            "📭 Нет выбранного сообщения\n\n"
            "Выберите сообщение из списка или создайте новое"
        )
        return

    status = "✅ Активно и выбрано для отправки"
    has_photo = "📷 Есть фото" if selected_message['photo_id'] else "📝 Только текст"

    text = (
        f"⭐ <b>ВЫБРАННОЕ СООБЩЕНИЕ ДЛЯ ОТПРАВКИ</b>\n\n"
        f"📝 <b>Сообщение:</b> {selected_message['name']}\n\n"
        f"<b>Статус:</b> {status}\n"
        f"<b>Тип:</b> {has_photo}\n"
        f"<b>Задержка:</b> {selected_message['delay']} секунд\n\n"
        f"<b>Текст сообщения:</b>\n{selected_message['text']}"
    )

    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=get_message_actions_keyboard(selected_message['id'], is_selected=True)
    )



@router.message(F.text == "📋 Список сообщений")
async def show_messages_list(message: Message):

    if not is_admin(message.from_user.id):
        return

    messages = db.get_messages()
    selected_message = db.get_selected_message()
    selected_id = selected_message['id'] if selected_message else None

    if not messages:
        await message.answer(
            "📭 Список сообщений пуст\n"
            "Добавьте первое сообщение через кнопку '➕ Добавить сообщение'"
        )
        return

    text = "📋 <b>Список сообщений:</b>\n\n"
    for msg in messages:
        if msg['id'] == selected_id:
            text += f"⭐ <b>{msg['name']}</b> (ВЫБРАНО)\n"
        else:
            text += f"📝 {msg['name']}\n"

        text += f"   ⏱️ Задержка: {msg['delay']}с\n\n"

    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=get_messages_list_keyboard(messages, selected_id)
    )


@router.callback_query(F.data == "back_to_admin")
async def back_to_admin_callback(callback: CallbackQuery):

    if not is_admin(callback.from_user.id):
        return

    await callback.message.delete()
    await callback.message.answer(
        "👨‍💻 <b>Админ-панель управления ботом</b>\n\n"
        "Выберите действие:",
        parse_mode="HTML",
        reply_markup=get_admin_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "back_to_list")
async def back_to_list_callback(callback: CallbackQuery):

    if not is_admin(callback.from_user.id):
        return

    messages = db.get_messages()
    selected_message = db.get_selected_message()
    selected_id = selected_message['id'] if selected_message else None

    if not messages:
        await callback.message.answer("📭 Список сообщений пуст")
        return

    text = "📋 <b>Список сообщений:</b>\n\n"
    for msg in messages:
        if msg['id'] == selected_id:
            text += f"⭐ <b>{msg['name']}</b> (ВЫБРАНО)\n"
        else:
            text += f"📝 {msg['name']}\n"

        text += f"   ⏱️ Задержка: {msg['delay']}с\n\n"

    await callback.message.answer(
        text,
        parse_mode="HTML",
        reply_markup=get_messages_list_keyboard(messages, selected_id)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("view_"))
async def show_message_details(callback: CallbackQuery):

    if not is_admin(callback.from_user.id):
        return

    message_id = int(callback.data.split("_")[1])
    message = db.get_message(message_id)
    selected_message = db.get_selected_message()

    if not message:
        await callback.answer("Сообщение не найдено")
        return

    is_selected = selected_message and message['id'] == selected_message['id']
    status = "⭐ ВЫБРАНО ДЛЯ ОТПРАВКИ" if is_selected else "📝 Обычное сообщение"
    has_photo = "📷 Есть фото" if message['photo_id'] else "📝 Только текст"

    text = (
        f"📝 <b>Сообщение:</b> {message['name']}\n\n"
        f"<b>Статус:</b> {status}\n"
        f"<b>Тип:</b> {has_photo}\n"
        f"<b>Задержка:</b> {message['delay']} секунд\n"
        f"<b>Создано:</b> {message['created_at'][:19]}\n\n"
        f"<b>Текст сообщения:</b>\n{message['text']}"
    )

    await callback.message.answer(
        text,
        parse_mode="HTML",
        reply_markup=get_message_actions_keyboard(message_id, is_selected)
    )
    await callback.answer()



@router.callback_query(F.data.startswith("select_"))
async def select_message(callback: CallbackQuery):

    if not is_admin(callback.from_user.id):
        return

    message_id = int(callback.data.split("_")[1])

    if db.set_selected_message(message_id):
        message = db.get_message(message_id)

        await callback.message.answer(
            f"✅ <b>Сообщение выбрано для отправки!</b>\n\n"
            f"📝 <b>{message['name']}</b>\n\n"
            f"Теперь при заявке на вступление будет отправляться именно это сообщение.",
            parse_mode="HTML",
            reply_markup=get_message_actions_keyboard(message_id, is_selected=True)
        )
    else:
        await callback.message.answer(
            "❌ Ошибка при выборе сообщения",
            reply_markup=get_message_actions_keyboard(message_id, is_selected=False)
        )

    await callback.answer()



@router.message(F.text == "➕ Добавить сообщение")
async def add_message_start(message: Message, state: FSMContext):

    if not is_admin(message.from_user.id):
        return

    await message.answer(
        "📝 <b>Добавление нового сообщения</b>\n\n"
        "Введите название для сообщения (макс. 100 символов):",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(AddMessageStates.waiting_for_name)


@router.message(AddMessageStates.waiting_for_name)
async def process_message_name(message: Message, state: FSMContext):

    if len(message.text) > 100:
        await message.answer("❌ Слишком длинное название (макс. 100 символов)")
        return

    await state.update_data(name=message.text)
    await message.answer(
        "📝 Теперь введите текст сообщения:\n\n"
        "<i>Можно использовать HTML разметку</i>",
        parse_mode="HTML"
    )
    await state.set_state(AddMessageStates.waiting_for_text)


@router.message(AddMessageStates.waiting_for_text)
async def process_message_text(message: Message, state: FSMContext):

    await state.update_data(text=message.text)
    await message.answer(
        "📸 Отправьте фото для сообщения (если нужно):\n\n"
        "<i>Отправьте фото или напишите 'нет'</i>",
        parse_mode="HTML"
    )
    await state.set_state(AddMessageStates.waiting_for_photo)


@router.message(AddMessageStates.waiting_for_photo, F.photo)
async def process_message_photo(message: Message, state: FSMContext):

    photo_id = message.photo[-1].file_id
    await state.update_data(photo_id=photo_id)
    await ask_for_delay(message, state)


@router.message(AddMessageStates.waiting_for_photo)
async def process_no_photo(message: Message, state: FSMContext):

    if message.text.lower() == 'нет':
        await state.update_data(photo_id=None)
        await ask_for_delay(message, state)


async def ask_for_delay(message: Message, state: FSMContext):

    data = await state.get_data()
    has_photo = "✅ Фото добавлено" if data.get('photo_id') else "❌ Без фото"

    await message.answer(
        f"{has_photo}\n\n"
        f"⏱️ Укажите задержку в секундах после отправки этого сообщения:\n"
        f"<i>Введите число (0 = отправка сразу)</i>",
        parse_mode="HTML"
    )
    await state.set_state(AddMessageStates.waiting_for_delay)


@router.message(AddMessageStates.waiting_for_delay)
async def process_message_delay(message: Message, state: FSMContext):

    try:
        delay = int(message.text)
        if delay < 0:
            raise ValueError

        data = await state.get_data()


        message_id = db.add_message(
            name=data['name'],
            text=data['text'],
            photo_id=data.get('photo_id'),
            delay=delay
        )

        await message.answer(
            f"✅ Сообщение успешно добавлено!\n\n"
            f"<b>Название:</b> {data['name']}\n"
            f"<b>Задержка:</b> {delay} сек.\n"
            f"<b>ID:</b> {message_id}",
            parse_mode="HTML",
            reply_markup=get_admin_keyboard()
        )

        await state.clear()

    except ValueError:
        await message.answer(
            "❌ Неверный формат задержки!\n"
            "Введите целое число (например: 5)"
        )


@router.callback_query(F.data.startswith("edit_"))
async def edit_message_text(callback: CallbackQuery, state: FSMContext):

    if not is_admin(callback.from_user.id):
        return

    message_id = int(callback.data.split("_")[1])
    message = db.get_message(message_id)

    if not message:
        await callback.answer("Сообщение не найдено")
        return

    await state.update_data(message_id=message_id)
    await callback.message.answer(
        f"✏️ <b>Редактирование сообщения</b>\n\n"
        f"<b>Текущий текст:</b>\n{message['text']}\n\n"
        f"Введите новый текст:",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(EditMessageStates.waiting_for_new_text)
    await callback.answer()


@router.message(EditMessageStates.waiting_for_new_text)
async def process_new_text(message: Message, state: FSMContext):

    data = await state.get_data()
    message_id = data['message_id']

    if db.update_message(message_id, text=message.text):
        await message.answer(
            "✅ Текст сообщения обновлен!",
            reply_markup=get_admin_keyboard()
        )
    else:
        await message.answer(
            "❌ Ошибка при обновлении",
            reply_markup=get_admin_keyboard()
        )

    await state.clear()


@router.callback_query(F.data.startswith("delay_"))
async def edit_message_delay(callback: CallbackQuery, state: FSMContext):

    if not is_admin(callback.from_user.id):
        return

    message_id = int(callback.data.split("_")[1])
    message = db.get_message(message_id)

    if not message:
        await callback.answer("Сообщение не найдено")
        return

    await state.update_data(message_id=message_id)
    await callback.message.answer(
        f"⏱️ <b>Изменение задержки</b>\n\n"
        f"<b>Текущая задержка:</b> {message['delay']} сек.\n\n"
        f"Введите новую задержку в секундах:",
        parse_mode="HTML",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(EditMessageStates.waiting_for_new_delay)
    await callback.answer()


@router.message(EditMessageStates.waiting_for_new_delay)
async def process_new_delay(message: Message, state: FSMContext):

    try:
        delay = int(message.text)
        if delay < 0:
            raise ValueError

        data = await state.get_data()
        message_id = data['message_id']

        if db.update_message(message_id, delay=delay):
            await message.answer(
                f"✅ Задержка обновлена: {delay} сек.",
                reply_markup=get_admin_keyboard()
            )
        else:
            await message.answer(
                "❌ Ошибка при обновлении",
                reply_markup=get_admin_keyboard()
            )

        await state.clear()

    except ValueError:
        await message.answer(
            "❌ Неверный формат задержки!\n"
            "Введите целое число (например: 5)"
        )



@router.callback_query(F.data.startswith("delete_"))
async def delete_message_confirm(callback: CallbackQuery):

    if not is_admin(callback.from_user.id):
        return

    message_id = int(callback.data.split("_")[1])
    message = db.get_message(message_id)

    if not message:
        await callback.answer("Сообщение не найдено")
        return

    await callback.message.answer(
        f"❌ <b>Подтверждение удаления</b>\n\n"
        f"Вы уверены, что хотите удалить сообщение:\n"
        f"<b>\"{message['name']}\"</b>?\n\n"
        f"Текст: {message['text'][:100]}...",
        parse_mode="HTML",
        reply_markup=get_confirm_delete_keyboard(message_id)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_delete_"))
async def confirm_delete_callback(callback: CallbackQuery):

    if not is_admin(callback.from_user.id):
        return

    message_id = int(callback.data.split("_")[2])

    if db.delete_message(message_id):
        await callback.message.answer(
            "✅ Сообщение удалено!",
            reply_markup=get_message_actions_keyboard(message_id, is_selected=False)
        )
    else:
        await callback.message.answer(
            "❌ Ошибка при удалении",
            reply_markup=get_message_actions_keyboard(message_id, is_selected=False)
        )
    await callback.answer()


@router.callback_query(F.data.startswith("cancel_delete_"))
async def cancel_delete_callback(callback: CallbackQuery):

    if not is_admin(callback.from_user.id):
        return

    message_id = int(callback.data.split("_")[2])
    message = db.get_message(message_id)
    selected_message = db.get_selected_message()

    if not message:
        await callback.answer("Сообщение не найдено")
        return

    is_selected = selected_message and message['id'] == selected_message['id']

    await callback.message.answer(
        "❌ Удаление отменено",
        reply_markup=get_message_actions_keyboard(message_id, is_selected)
    )
    await callback.answer()



@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message):

    if not is_admin(message.from_user.id):
        return

    stats = db.get_statistics()
    selected_message = db.get_selected_message()

    selected_text = "📭 Нет выбранного" if not selected_message else f"📝 {selected_message['name']}"

    text = (
        f"📊 <b>Статистика бота</b>\n\n"
        f"📝 <b>Сообщений всего:</b> {stats['total_messages']}\n"
        f"⭐ <b>Выбранное сообщение:</b> {selected_text}\n"
        f"👥 <b>Всего заявок:</b> {stats['total_requests']}\n\n"
        f"<i>Бот отправляет только ВЫБРАННОЕ сообщение при заявке</i>"
    )

    await message.answer(text, parse_mode="HTML")