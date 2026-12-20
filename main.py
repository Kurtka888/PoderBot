import asyncio
import logging

from aiogram import Bot, Dispatcher, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import BOT_TOKEN, OWNER_ID, PROJECT_NAME, VERSION
from database.db import init_db
from handlers.menu import router as menu_router
from handlers.bots import router as bots_router
from services.child_runner import start_child_bots, stop_all_bots
from handlers.admins import router as admins_router
from handlers.requests import router as requests_router


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = Router()


def main_menu():
    builder = InlineKeyboardBuilder()

    builder.button(text="🤖 Мои боты", callback_data="my_bots")
    builder.button(text="📊 Статистика", callback_data="statistics")
    builder.button(text="👥 Администраторы", callback_data="admins")
    builder.button(text="📥 Обращения", callback_data="requests")
    builder.button(text="⚙️ Настройки", callback_data="settings")
    builder.button(text="📋 Журнал действий", callback_data="logs")

    builder.adjust(2, 2, 2)

    return builder.as_markup()


@router.message(CommandStart())
async def start_handler(message: Message):
    if OWNER_ID is None or message.from_user.id != OWNER_ID:
        await message.answer(
            "⛔ У вас нет доступа к панели управления."
        )
        return

    await message.answer(
        f"🤖 <b>{PROJECT_NAME}</b>\n"
        f"Версия: {VERSION}\n\n"
        "Добро пожаловать в центр управления!\n\n"
        "Выберите нужный раздел:",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )


@router.message(Command("myid"))
async def my_id_handler(message: Message):
    await message.answer(
        f"Ваш Telegram ID: <code>{message.from_user.id}</code>",
        parse_mode="HTML"
    )


async def main():
    if not BOT_TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN!")

    logger.info("Инициализация базы данных...")
    await init_db()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(router)
    dp.include_router(bots_router)
    dp.include_router(menu_router)
    dp.include_router(admins_router)
    dp.include_router(requests_router)
    
    logger.info(
        "Запуск %s версии %s",
        PROJECT_NAME,
        VERSION
    )

    try:
        await start_child_bots()

        await dp.start_polling(
            bot,
            close_bot_session=False
        )

    finally:
        logger.info("Остановка дочерних ботов...")
        await stop_all_bots()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
