import asyncio
import logging

from aiogram import Bot, Dispatcher

from handlers.child import create_child_router
from services.bot_manager import (
get_child_bots,
get_child_bot_token
)

logger = logging.getLogger(name)

running_bots = {}

async def run_child_bot(bot_id: int, token: str):
bot = None

try:
    bot = Bot(token=token)
    dp = Dispatcher()

    dp.include_router(create_child_router(bot_id))

    info = await bot.get_me()

    logger.info(
        "Запущен @%s (ID: %s)",
        info.username,
        bot_id
    )

    await dp.start_polling(
        bot,
        handle_signals=False
    )

except asyncio.CancelledError:
    logger.info("Остановка бота ID %s", bot_id)
    raise

except Exception:
    logger.exception(
        "Ошибка работы бота ID %s",
        bot_id
    )

finally:
    if bot:
        await bot.session.close()

async def start_one_bot(bot_id: int):
if bot_id in running_bots:
return

token = await get_child_bot_token(bot_id)

if not token:
    logger.error("Нет токена бота ID %s", bot_id)
    return

task = asyncio.create_task(
    run_child_bot(bot_id, token)
)

running_bots[bot_id] = task

def cleanup(completed_task):
    running_bots.pop(bot_id, None)

    if completed_task.cancelled():
        return

    error = completed_task.exception()

    if error:
        logger.error(
            "Задача бота ID %s завершилась с ошибкой: %s",
            bot_id,
            error
        )

task.add_done_callback(cleanup)

async def stop_one_bot(bot_id: int):
task = running_bots.get(bot_id)

if task:
    task.cancel()

    try:
        await task
    except asyncio.CancelledError:
        pass

async def stop_all_bots():
bot_ids = list(running_bots.keys())

for bot_id in bot_ids:
    await stop_one_bot(bot_id)

async def start_child_bots():
bots = await get_child_bots()

for bot_id, username, name, active in bots:
    if active:
        await start_one_bot(bot_id)
