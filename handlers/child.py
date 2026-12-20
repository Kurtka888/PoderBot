import logging
import aiosqlite

from aiogram import Router
from aiogram.types import Message


logger = logging.getLogger(__name__)

DB_PATH = "database/poderbot.db"


def get_message_type(message: Message):
    if message.text:
        return "text"
    elif message.photo:
        return "photo"
    elif message.video:
        return "video"
    elif message.document:
        return "document"
    elif message.voice:
        return "voice"
    elif message.audio:
        return "audio"
    elif message.sticker:
        return "sticker"
    elif message.animation:
        return "animation"
    else:
        return "other"


async def save_user_message(
    bot_id: int,
    message: Message
):
    user = message.from_user

    if user is None:
        return None

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """
            INSERT OR IGNORE INTO users
            (
                telegram_id,
                bot_id,
                username,
                first_name
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user.id,
                bot_id,
                user.username,
                user.first_name
            )
        )

        cursor = await db.execute(
            """
            SELECT id, is_blocked
            FROM users
            WHERE telegram_id = ? AND bot_id = ?
            """,
            (user.id, bot_id)
        )

        user_data = await cursor.fetchone()

        if not user_data:
            return None

        internal_user_id, is_blocked = user_data

        if is_blocked:
            return None

        await db.execute(
            """
            INSERT INTO messages
            (
                bot_id,
                user_id,
                direction,
                message_type,
                telegram_message_id
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                bot_id,
                internal_user_id,
                "incoming",
                get_message_type(message),
                message.message_id
            )
        )

        await db.commit()

    return internal_user_id


def create_child_router(bot_id: int):
    router = Router()

    @router.message()
    async def receive_user_message(message: Message):
        if message.from_user is None:
            return

        if message.from_user.is_bot:
            return

        try:
            user_id = await save_user_message(
                bot_id,
                message
            )

            if user_id is None:
                return

            await message.answer(
                "✅ Ваше обращение получено!\n\n"
                "Ожидайте ответа администратора."
            )

        except Exception:
            logger.exception(
                "Ошибка обработки обращения. "
                "Bot ID: %s, User ID: %s",
                bot_id,
                message.from_user.id
            )

            await message.answer(
                "⚠️ Не удалось обработать сообщение. "
                "Попробуйте немного позже."
            )

    return router
