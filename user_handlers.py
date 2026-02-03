import asyncio
from typing import Dict
from aiogram import Router, F, Bot
from aiogram.types import Message, ChatJoinRequest
from aiogram.filters import Command
from config import config
from database import db

router = Router()

sending_tasks: Dict[str, asyncio.Task] = {}


def is_admin(user_id: int) -> bool:
    """Проверка является ли пользователь администратором"""
    return user_id in config.ADMIN_IDS


@router.message(Command("start"))
async def start_command(message: Message):
    """Обработка команды /start"""
    user_id = message.from_user.id

    if is_admin(user_id):
        from keyboards import get_admin_keyboard
        await message.answer(
            "👋 Привет, администратор!\n"
            "Используйте кнопки ниже для управления ботом:",
            reply_markup=get_admin_keyboard()
        )
        return

    try:
        await message.answer_sticker(config.DEFAULT_STICKER)
    except:
        await message.answer("✅")


async def send_message_with_delay(bot: Bot, user_id: int, message_data: dict) -> bool:

    try:

        delay = message_data.get('delay', 0)

        if delay > 0:
            print(f"⏱️ [User {user_id}] Ожидание {delay} секунд перед отправкой...")

            await asyncio.sleep(delay)

            print(f"⏱️ [User {user_id}] Задержка завершена, отправляю сообщение...")

        if message_data.get('photo_id'):
            await bot.send_photo(
                chat_id=user_id,
                photo=message_data['photo_id'],
                caption=message_data['text'],
                parse_mode="HTML"
            )
            print(f"✅ [User {user_id}] Отправлено фото-сообщение")
        else:

            await bot.send_message(
                chat_id=user_id,
                text=message_data['text'],
                parse_mode="HTML"
            )
            print(f"✅ [User {user_id}] Отправлено текстовое сообщение")

        return True

    except asyncio.CancelledError:

        print(f"❌ [User {user_id}] Отправка отменена")
        return False

    except Exception as e:
        error_msg = str(e).lower()

        if "bot was blocked by the user" in error_msg:
            print(f"❌ [User {user_id}] Пользователь заблокировал бота")
        elif "user is deactivated" in error_msg:
            print(f"❌ [User {user_id}] Аккаунт пользователя удален/деактивирован")
        elif "chat not found" in error_msg:
            print(f"❌ [User {user_id}] Чат не найден (пользователь не начал диалог с ботом)")
        elif "peer_id_invalid" in error_msg:
            print(f"❌ [User {user_id}] Неверный ID пользователя")
        elif "forbidden" in error_msg:
            print(f"❌ [User {user_id}] Нет доступа к пользователю")
        else:
            print(f"❌ [User {user_id}] Ошибка отправки: {e}")

        return False


@router.chat_join_request()
async def handle_join_request(join_request: ChatJoinRequest, bot: Bot):

    user = join_request.from_user
    chat = join_request.chat

    db.log_request(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        channel_id=str(chat.id)
    )

    selected_message = db.get_selected_message()

    if not selected_message:
        print(f"⚠️ [User {user.id}] Нет выбранного сообщения для отправки")
        return

    task_id = f"send_{user.id}_{selected_message['id']}"

    try:

        task = asyncio.create_task(
            send_message_with_delay(bot, user.id, selected_message)
        )

        sending_tasks[task_id] = task

        print(f"🚀 [User {user.id}] Задача отправки создана. "
              f"Сообщение: '{selected_message['name']}', "
              f"Задержка: {selected_message.get('delay', 0)}с")

        task.add_done_callback(lambda t: cleanup_task(t, task_id, user.id))

    except Exception as e:
        print(f"❌ [User {user.id}] Ошибка при создании задачи отправки: {e}")


def cleanup_task(task: asyncio.Task, task_id: str, user_id: int):

    try:
        if task.done():
            if task.cancelled():
                print(f"🛑 [Task {task_id}] Задача отменена")
            elif task.exception() is not None:
                exc = task.exception()
                print(f"❌ [Task {task_id}] Задача завершилась с ошибкой: {exc}")
            else:
                result = task.result()
                status = "успешно" if result else "с ошибкой"
                print(f"✅ [Task {task_id}] Задача завершена {status}")

    except Exception as e:
        print(f"⚠️ [Task {task_id}] Ошибка в cleanup: {e}")

    finally:
        if task_id in sending_tasks:
            del sending_tasks[task_id]
            print(f"🧹 [Task {task_id}] Задача удалена из отслеживания")


async def cancel_user_sending(user_id: int) -> bool:

    tasks_to_cancel = []

    for task_id, task in sending_tasks.items():
        if task_id.startswith(f"send_{user_id}_"):
            tasks_to_cancel.append((task_id, task))

    if not tasks_to_cancel:
        print(f"⚠️ [User {user_id}] Нет активных задач для отмены")
        return False

    for task_id, task in tasks_to_cancel:
        if not task.done():
            task.cancel()
            print(f"🛑 [User {user_id}] Задача {task_id} отменена")

    return True


async def get_active_sending_count() -> int:
    active_count = 0
    for task_id, task in sending_tasks.items():
        if not task.done():
            active_count += 1

    return active_count


@router.message(F.text == "✅")
async def handle_sticker_reply(message: Message):

    pass


@router.message(Command("status"))
async def status_command(message: Message):
    """Показать статус отправки (только для админов)"""
    if not is_admin(message.from_user.id):
        return

    active_count = await get_active_sending_count()
    total_tasks = len(sending_tasks)

    status_text = (
        f"📊 <b>Статус отправки сообщений</b>\n\n"
        f"🔄 <b>Активных задач:</b> {active_count}\n"
        f"📋 <b>Всего задач:</b> {total_tasks}\n"
        f"💾 <b>Сообщений в БД:</b> {len(db.get_messages())}\n\n"
        f"<i>Бот обрабатывает заявки асинхронно</i>"
    )

    await message.answer(status_text, parse_mode="HTML")


@router.message(Command("cancel_all"))
async def cancel_all_command(message: Message):
    """Отмена всех активных отправок (только для админов)"""
    if not is_admin(message.from_user.id):
        return

    cancelled_count = 0
    for task_id, task in list(sending_tasks.items()):
        if not task.done():
            task.cancel()
            cancelled_count += 1

    if cancelled_count > 0:
        await message.answer(f"✅ Отменено {cancelled_count} активных отправок")
    else:
        await message.answer("⚠️ Нет активных отправок для отмены")