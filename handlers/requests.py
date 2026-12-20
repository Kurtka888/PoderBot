from aiogram import Router, F
from aiogram.types import CallbackQuery
import aiosqlite

from config import DB_PATH


router = Router()


@router.callback_query(F.data.startswith("request_take:"))
async def take_request(callback: CallbackQuery):
    user_id = int(callback.data.split(":")[1])
    admin_id = callback.from_user.id

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            SELECT id, bot_id
            FROM users
            WHERE id = ?
        """, (user_id,))

        user = await cursor.fetchone()

        if not user:
            await callback.answer(
                "Пользователь не найден.",
                show_alert=True
            )
            return

        database_user_id, bot_id = user

        cursor = await db.execute("""
            SELECT admin_tag
            FROM admins
            WHERE telegram_id = ? AND bot_id = ?
        """, (admin_id, bot_id))

        admin = await cursor.fetchone()

        if not admin:
            await callback.answer(
                "У вас нет прав администратора этого бота.",
                show_alert=True
            )
            return

        cursor = await db.execute("""
            SELECT assigned_admin_id
            FROM users
            WHERE id = ?
        """, (database_user_id,))

        assignment = await cursor.fetchone()

        if assignment and assignment[0] is not None:
            await callback.answer(
                "Обращение уже закреплено за администратором.",
                show_alert=True
            )
            return

        await db.execute("""
            UPDATE users
            SET assigned_admin_id = ?
            WHERE id = ?
        """, (admin_id, database_user_id))

        await db.commit()

    await callback.answer(
        "Обращение закреплено за вами!"
    )

    await callback.message.answer(
        f"👤 Пользователь закреплён за вами.\n"
        f"🏷 Ваш тег: {admin[0]}"
    )


@router.callback_query(F.data == "request_my")
async def my_requests(callback: CallbackQuery):
    admin_id = callback.from_user.id

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            SELECT id, telegram_id, username, first_name
            FROM users
            WHERE assigned_admin_id = ?
            ORDER BY id DESC
        """, (admin_id,))

        users = await cursor.fetchall()

    if not users:
        text = "У вас пока нет закреплённых пользователей."
    else:
        text = "📥 <b>Ваши обращения:</b>\n\n"

        for user in users:
            text += (
                f"👤 {user[3] or 'Без имени'}\n"
                f"🆔 ID: <code>{user[1]}</code>\n"
                f"📌 Запись: {user[0]}\n\n"
            )

    await callback.message.answer(
        text,
        parse_mode="HTML"
    )

    await callback.answer()


@router.callback_query(F.data.startswith("request_release:"))
async def release_request(callback: CallbackQuery):
    user_id = int(callback.data.split(":")[1])
    admin_id = callback.from_user.id

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            UPDATE users
            SET assigned_admin_id = NULL
            WHERE id = ?
              AND assigned_admin_id = ?
        """, (user_id, admin_id))

        await db.commit()

        if cursor.rowcount == 0:
            await callback.answer(
                "Пользователь не закреплён за вами.",
                show_alert=True
            )
            return

    await callback.answer(
        "Пользователь освобождён."
    )


@router.callback_query(F.data.startswith("request_transfer:"))
async def transfer_request(callback: CallbackQuery):
    await callback.answer(
        "Передачу коллеге реализуем следующим этапом.",
        show_alert=True
    )
