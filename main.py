import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage

from config import config
from database import db
from user_handlers import router as user_router
from admin_handlers import router as admin_router

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)


async def main():

    if not config.BOT_TOKEN or config.BOT_TOKEN == "ВАШ_ТОКЕН_ОТ_BOTFATHER":
        print("=" * 60)
        print("❌ ОШИБКА: BOT_TOKEN не настроен!")
        print("=" * 60)
        print("Откройте config.py и замените BOT_TOKEN на реальный токен")
        print("Токен можно получить у @BotFather в Telegram")
        print("=" * 60)
        return

    if not config.ADMIN_IDS:
        print("⚠️ ВНИМАНИЕ: ADMIN_IDS пуст!")
        print("Добавьте ваш ID в config.py (можно узнать через @userinfobot)")

    if not config.CHANNEL_ID:
        print("⚠️ ВНИМАНИЕ: CHANNEL_ID не установлен!")
        print("Добавьте ID вашего канала в config.py")

    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.include_router(user_router)
    dp.include_router(admin_router)

    print("=" * 60)
    print("🤖 БОТ ДЛЯ ОБРАБОТКИ ЗАЯВОК В КАНАЛ")
    print("=" * 60)
    print(f"📢 Канал ID: {config.CHANNEL_ID}")
    print(f"👑 Администраторов: {len(config.ADMIN_IDS)}")
    print(f"💾 База данных: {config.DB_FILE}")
    print("=" * 60)
    print("\n📋 КОМАНДЫ:")
    print("   /start - запустить бота")
    print("   /admin - админ-панель (только для админов)")
    print("\n⚙️ ВАЖНО:")
    print("   1. Добавьте бота как админа в ваш канал")
    print("   2. Включите 'Заявки на вступление' в настройках канала")
    print("   3. Дайте боту права: 'Просмотр заявок' и 'Отправка сообщений'")
    print("=" * 60)

    try:
        await dp.start_polling(bot)

    except KeyboardInterrupt:
        print("\n🛑 Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
    finally:
        await bot.session.close()
        print("👋 Бот завершил работу")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 До свидания!")