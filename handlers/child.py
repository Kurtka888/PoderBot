from aiogram import Router
from aiogram.types import Message
import aiosqlite

from config import DB_PATH


def create_child_router(bot_id: int):
    router = Router()

    async def save_message(message: Message):
        user = message.from_user

        if not user:
            return

        async with aiosqlite.connect(DB_PATH) as db:

            await db.execute("""
                INSERT OR IGNORE INTO users
                (telegram_id, bot_id, username, first_name)
                VALUES (?, ?, ?, ?)
            """, (
                user.id,
                bot_id,
                user.username,
                user.first_name
            ))

            cursor = await db.execute("""
                SELECT id, is_blocked
                FROM users
                WHERE telegram_id = ? AND bot_id = ?
            """, (user.id, bot_id))

            user_data = await cursor.fetchone()

            if not user_data:
                return

            user_id, is_blocked = user_data

            if is_blocked:
                return

            message_text = message.text
            caption = message.caption
            file_id = None
            message_type = "text"

            if message.photo:
                message_type = "photo"
                file_id = message.photo[-1].file_id

            elif message.video:
                message_type = "video"
                file_id = message.video.file_id

            elif message.document:
                message_type = "document"
                file_id = message.document.file_id

            elif message.voice:
                message_type = "voice"
                file_id = message.voice.file_id

            elif message.audio:
                message_type = "audio"
                file_id = message.audio.file_id

            elif message.video_note:
                message_type = "video_note"
                file_id = message.video_note.file_id

            elif message.sticker:
                message_type = "sticker"
                file_id = message.sticker.file_id

            elif message.animation:
                message_type = "animation"
                file_id = message.animation.file_id

            await db.execute("""
                INSERT INTO messages (
                    bot_id,
                    user_id,
                    direction,
                    message_type,
                    telegram_message_id,
                    message_text,
                    caption,
                    file_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                bot_id,
                user_id,
                "incoming",
                message_type,
                message.message_id,
                message_text,
                caption,
                file_id
            ))

            await db.commit()

        await message.answer(
            "✅ Ваше сообщение получено!\n"
            "Ожидайте ответа администратора."
        )

    @router.message()
    async def handle_message(message: Message):
        await save_message(message)

    return router
