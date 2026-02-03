from dataclasses import dataclass


@dataclass
class Config:
    #ВСТАВЬТЕ ВАШ ТОКЕН БОТА СЮДА
    BOT_TOKEN: str = ""

    ADMIN_IDS = [132123123, 12312314123]  # Замените на реальные ID

    # ID канала
    CHANNEL_ID: str = -1231231231

    # Настройки базы данных
    DB_FILE: str = "bot_database.db"

    # Стикер для обычных пользователей при /start
    DEFAULT_STICKER: str = "✅"
    DELAY_BETWEEN_MESSAGES: int = 1  # секунды между сообщениями не трогать


if Config.BOT_TOKEN == "ВАШ_ТОКЕН_ОТ_BOTFATHER":
    print("=" * 60)
    print("❌ ОШИБКА: Замените BOT_TOKEN на реальный токен!")
    print("=" * 60)
    print("1. Откройте config.py в редакторе")
    print("2. Найдите строку: BOT_TOKEN = 'ВАШ_ТОКЕН...'")
    print("3. Замените на ваш токен от @BotFather")
    print("Пример: BOT_TOKEN = '1234567890:ABCdefGHIjklMNOpqrsTUVwxyz'")
    print("=" * 60)
    exit(1)

config = Config()