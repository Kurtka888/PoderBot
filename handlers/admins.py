from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
import aiosqlite

from config import DB_PATH
from states.admin_states import AdminStates
from keyboards.admins import admins_menu, admin_cancel_keyboard


router = Router()


@router.callback_query(F.data == "admins")
async def open_admins(callback: CallbackQuery):
    await callback.message.edit_text(
        "👥 Управление администраторами",
        reply_markup=admins_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "admin_add")
async def add_admin_start(
    callback: CallbackQuery,
    state: FSMContext
):
    await state.set_state(
        AdminStates.waiting_for_telegram_id
    )

    await callback.message.answer(
        "Введите Telegram ID нового администратора:",
        reply_markup=admin_cancel_keyboard()
    )

    await callback.answer()


@router.message(AdminStates.waiting_for_telegram_id)
async def receive_admin_id(
    message: Message,
    state: FSMContext
):
    try:
        telegram_id = int(message.text.strip())

        if telegram_id <= 0:
            raise ValueError

    except (ValueError, AttributeError):
        await message.answer(
            "❌ Введите корректный числовой Telegram ID."
        )
        return

    await state.update_data(
        telegram_id=telegram_id
    )

    await state.set_state(
        AdminStates.waiting_for_admin_tag
    )

    await message.answer(
        "Введите персональный тег администратора.\n"
        "Например: support_1"
    )


@router.message(AdminStates.waiting_for_admin_tag)
async def receive_admin_tag(
    message: Message,
    state: FSMContext
):
    tag = (message.text or "").strip()

    if not tag or len(tag) > 32:
        await message.answer(
            "❌ Тег должен содержать от 1 до 32 символов."
        )
        return

    data = await state.get_data()
    telegram_id = data["telegram_id"]

    await state.update_data(tag=tag)

    await state.set_state(
        AdminStates.waiting_for_bot_id
    )

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            SELECT id, bot_username
            FROM child_bots
            WHERE active = 1
            ORDER BY id
        """)

        bots = await cursor.fetchall()

    if not bots:
        await state.clear()
        await message.answer(
            "❌ Сначала подключите хотя бы одного дочернего бота."
        )
        return

    from aiogram.utils.keyboard import InlineKeyboardBuilder

    builder = InlineKeyboardBuilder()

    for bot_id, username in bots:
        builder.button(
            text=f"🤖 @{username}",
            callback_data=f"admin_assign_bot:{bot_id}"
        )

    builder.adjust(1)

    await message.answer(
        f"Выберите бота для администратора с ID {telegram_id}:",
        reply_markup=builder.as_markup()
    )


@router.callback_query(F.data.startswith("admin_assign_bot:"))
async def assign_admin_to_bot(
    callback: CallbackQuery,
    state: FSMContext
):
    if await state.get_state() != AdminStates.waiting_for_bot_id.state:
        await callback.answer(
            "Сессия добавления завершена.",
            show_alert=True
        )
        return

    try:
        bot_id = int(callback.data.split(":")[1])
    except (ValueError, IndexError):
        await callback.answer("Некорректный ID бота.")
        return

    data = await state.get_data()

    telegram_id = data["telegram_id"]
    tag = data["tag"]

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            SELECT id
            FROM child_bots
            WHERE id = ? AND active = 1
            """,
            (bot_id,)
        )

        if not await cursor.fetchone():
            await callback.answer(
                "Этот бот больше недоступен.",
                show_alert=True
            )
            return

        await db.execute(
            """
            INSERT INTO admins
            (bot_id, telegram_id, admin_tag)
            VALUES (?, ?, ?)
            """,
            (bot_id, telegram_id, tag)
        )

        await db.commit()

    await state.clear()

    await callback.message.edit_text(
        f"✅ Администратор добавлен!\n\n"
        f"Telegram ID: {telegram_id}\n"
        f"Тег: {tag}\n"
        f"ID дочернего бота: {bot_id}",
        reply_markup=admins_menu()
    )

    await callback.answer()


@router.callback_query(F.data == "admin_list")
async def list_admins(callback: CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            SELECT admins.telegram_id,
                   admins.admin_tag,
                   child_bots.bot_username
            FROM admins
            LEFT JOIN child_bots
            ON admins.bot_id = child_bots.id
            ORDER BY admins.id
        """)

        admins = await cursor.fetchall()

    if not admins:
        text = "Список администраторов пока пуст."
    else:
        text = "👥 <b>Список администраторов:</b>\n\n"

        for telegram_id, tag, username in admins:
            text += (
                f"👤 ID: <code>{telegram_id}</code>\n"
                f"🏷 Тег: {tag}\n"
                f"🤖 Бот: @{username or 'неизвестен'}\n\n"
            )

    await callback.message.edit_text(
        text,
       
