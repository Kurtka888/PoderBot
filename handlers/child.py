from html import escape
from aiogram import Router
from aiogram.types import Message
import aiosqlite
from config import DB_PATH
from keyboards.requests import request_keyboard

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

                    cursor = await db.execute(
            """
            SELECT telegram_id
            FROM admins
            WHERE bot_id = ?
            """,
            (bot_id,)
        )

        admins = await cursor.fetchall()
            await db.commit()

            user = message.from_user

            username = (
                f"@{user.username}"
                if user.username
                else "не указан"
            )

            admin_text = (
                "📩 <b>Новое обращение!</b>\n\n"
                f"🤖 ID бота: <code>{bot_id}</code>\n"
                f"👤 Пользователь: {escape(user.full_name)}\n"
                f"🔗 Username: {escape(username)}\n"
                f"🆔 Telegram ID: <code>{user.id}</code>\n"
            )

            for admin in admins:
                admin_id = admin[0]

                try:
                    await message.bot.send_message(
                        chat_id=admin_id,
                        text=admin_text,
                        parse_mode="HTML",
                        reply_markup=request_keyboard(user_id)
                    )

                    await message.bot.copy_message(
                        chat_id=admin_id,
                        from_chat_id=message.chat.id,
                        message_id=message.message_id
                    )

                except Exception:
                    logger.exception(
                        "Не удалось отправить обращение "
                        "администратору %s",
                        admin_id
                    )        
        await message.answer(
            "✅ Ваше сообщение получено!\n"
            "Ожидайте ответа администратора."
        )

    @router.message()
    async def handle_message(message: Message):
        await save_message(message)

    return router
