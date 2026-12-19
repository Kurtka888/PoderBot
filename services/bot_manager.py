from aiogram import Bot
import aiosqlite

DB_PATH = "database/poderbot.db"
MAX_CHILD_BOTS = 10

async def get_bot_info(token: str):
"""Проверка токена и получение информации о боте."""
bot = Bot(token=token)

try:
    info = await bot.get_me()

    return {
        "id": info.id,
        "username": info.username,
        "name": info.first_name
    }

except Exception:
    return None

finally:
    await bot.session.close()

async def add_child_bot(token: str):
"""Добавление дочернего бота."""

info = await get_bot_info(token)

if not info:
    return False, "❌ Токен недействителен."

async with aiosqlite.connect(DB_PATH) as db:

    cursor = await db.execute(
        "SELECT COUNT(*) FROM child_bots WHERE active = 1"
    )
    count = (await cursor.fetchone())[0]

    if count >= MAX_CHILD_BOTS:
        return False, "❌ Достигнут лимит в 10 ботов."

    cursor = await db.execute(
        "SELECT id FROM child_bots WHERE bot_username = ?",
        (info["username"],)
    )

    if await cursor.fetchone():
        return False, "⚠️ Этот бот уже подключён."

    await db.execute("""
        INSERT INTO child_bots
        (bot_token, bot_username, bot_name, active)
        VALUES (?, ?, ?, 1)
    """, (
        token,
        info["username"],
        info["name"]
    ))

    await db.commit()

return True, f"✅ Бот @{info['username']} подключён!"

async def get_child_bots():
"""Получение списка подключённых ботов."""

async with aiosqlite.connect(DB_PATH) as db:
    cursor = await db.execute("""
        SELECT id, bot_username, bot_name, active
        FROM child_bots
        ORDER BY id
    """)

    return await cursor.fetchall()
