import asyncio
import logging

from aiogram import Bot, Dispatcher

from handlers.child import create_child_router
from services.bot_manager import (
get_child_bots,
get_child_bot_token
)

logger = logging.getLogger(name)

async def run_child_bot(bot_id: int, token: str):
bot = Bot(token=token)
dp = Dispatcher()

dp.include_router(create_child_router(bot_id))

try:
    info = await bot.get_me()

    logger.info(
        "Запущен дочерний бот @%s (ID: %s)",
        info.username,
        bot_id
    )

    await dp.start_polling(
        bot,
        handle_signals=False
    )

except Exception:
    logger.exception(
        "Ошибка работы дочернего бота ID %s",
        bot_id
    )

finally:
    await bot.session.close()

async def start_child_bots():
bots = await get_child_bots()

tasks = []

for bot_id, username, name, active in bots:
    if not active:
        continue

    try:
        token = await get_child_bot_token(bot_id)

        if not token:
            logger.error(
                "Не найден токен дочернего бота ID %s",
                bot_id
            )
            continue

        tasks.append(
            asyncio.create_task(
                run_child_bot(bot_id, token)
            )
        )

    except Exception:
        logger.exception(
            "Не удалось подготовить бота ID %s",
            bot_id
        )

if tasks:
    await asyncio.gather(*tasks)
