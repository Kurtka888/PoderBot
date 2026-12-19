import os
from dotenv import load_dotenv

# Загрузка переменных окружения
load_dotenv()

# Токен главного бота
BOT_TOKEN = os.getenv("BOT_TOKEN")

# ID владельца платформы
OWNER_ID = os.getenv("OWNER_ID")

if OWNER_ID:
    OWNER_ID = int(OWNER_ID)

# Максимальное количество дочерних ботов
MAX_CHILD_BOTS = 10

# Название платформы
PROJECT_NAME = "PoderBot"

# Версия
VERSION = "0.1.0"
