from aiogram import Bot
import aiosqlite

from services.encryption import encrypt_token, decrypt_token


DB_PATH = "database/poderbot.db"
MAX_CHILD_BOTS = 10


async def get_bot_info(token: str):
    bot = None

    try:
        bot = Bot(token=token)
        info = await bot.get_me()

        return {
            "id": info.id,
            "username": info.username,
            "name": info.first_name
        }

    except Exception:
        return None

    finally:
        if bot:
            await bot.session.close()


async def add_child_bot(token: str):
    info = await get_bot_info(token)

    if not info:
        return False, "❌ Токен недействителен.", None

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM child_bots WHERE active = 1"
        )

        count = (await cursor.fetchone())[0]

        if count >= MAX_CHILD_BOTS:
            return False, "❌ Достигнут лимит в 10 ботов.", None

        cursor = await db.execute(
            "SELECT id FROM child_bots WHERE bot_username = ?",
            (info["username"],)
        )

        if await cursor.fetchone():
            return False, "⚠️ Этот бот уже подключён.", None

        encrypted_token = encrypt_token(token)

        cursor = await db.execute(
            """
            INSERT INTO child_bots
            (bot_token_encrypted, bot_username, bot_name, active)
            VALUES (?, ?, ?, 1)
            """,
            (
                encrypted_token,
                info["username"],
                info["name"]
            )
        )

        bot_id = cursor.lastrowid

        await db.commit()

    return (
        True,
        f"✅ Бот @{info['username']} подключён! ID: {bot_id}",
        bot_id
    )


async def get_child_bots():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT id, bot_username, bot_name, active
            FROM child_bots
            ORDER BY id
            """
        )

        return await cursor.fetchall()


async def get_child_bot_token(bot_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT bot_token_encrypted
            FROM child_bots
            WHERE id = ?
            """,
            (bot_id,)
        )

        row = await cursor.fetchone()

    if not row:
        return None

    return decrypt_token(row[0])
