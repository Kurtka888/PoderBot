import logging
from html import escape

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

from config import OWNER_ID
from keyboards.bots import bots_menu
from services.bot_manager import add_child_bot, get_child_bots
from states.bot_states import BotStates
from services.child_runner import start_one_bot


logger = logging.getLogger(__name__)

router = Router()


async def check_access(user_id: int) -> bool:
    return OWNER_ID is not None and user_id == OWNER_ID


@router.callback_query(F.data == "my_bots")
async def open_bots(callback: CallbackQuery):
    if not await check_access(callback.from_user.id):
        await callback.answer(
            "⛔ Нет доступа!",
            show_alert=True
        )
        return

    await callback.message.edit_text(
        "🤖 <b>Управление ботами</b>\n\nВыберите действие:",
        reply_markup=bots_menu(),
        parse_mode="HTML"
    )

    await callback.answer()


@router.callback_query(F.data == "list_bots")
async def list_bots(callback: CallbackQuery):
    if not await check_access(callback.from_user.id):
        await callback.answer(
            "⛔ Нет доступа!",
            show_alert=True
        )
        return

    bots = await get_child_bots()

    if not bots:
        text = "📭 Пока нет подключённых ботов."
    else:
        text = "📋 <b>Подключённые боты:</b>\n\n"

        for bot_id, username, name, active in bots:
            status = "🟢 Активен" if active else "🔴 Отключён"

            text += (
                f"ID: {bot_id}\n"
                f"Название: {escape(name or 'Без названия')}\n"
                f"Username: @{escape(username or 'unknown')}\n"
                f"Статус: {status}\n\n"
            )

    await callback.message.edit_text(
        text,
        reply_markup=bots_menu(),
        parse_mode="HTML"
    )

    await callback.answer()


@router.callback_query(F.data == "add_bot")
async def add_bot_start(
    callback: CallbackQuery,
    state: FSMContext
):
    if not await check_access(callback.from_user.id):
        await callback.answer(
            "⛔ Нет доступа!",
            show_alert=True
        )
        return

    await state.set_state(BotStates.waiting_for_token)

    await callback.message.answer(
        "➕ <b>Добавление дочернего бота</b>\n\n"
        "Для отмены отправьте /cancel.",
        parse_mode="HTML"
    )

    await callback.answer()


@router.message(
    BotStates.waiting_for_token,
    F.text != "/cancel"
)
async def receive_bot_token(
    message: Message,
    state: FSMContext
):
    if not await check_access(message.from_user.id):
        await state.clear()
        return

    token = message.text.strip() if message.text else ""

    try:
        await message.delete()
    except Exception:
        logger.warning(
            "Не удалось удалить сообщение с токеном."
        )

    if not token:
        await message.answer(
            "❌ Отправьте текстовый токен."
        )
        return

    if len(token) > 200:
        await message.answer(
            "❌ Некорректный формат токена."
        )
        return

    await message.answer("⏳ Проверяю токен...")

    try:
        success, result, bot_id = await add_child_bot(token)

        await message.answer(result)

        if success:
            await state.clear()

            await start_one_bot(bot_id)

            await message.answer(
                "🤖 Управление ботами:",
                reply_markup=bots_menu()
            )

    except Exception:
        logger.exception(
            "Ошибка при добавлении дочернего бота."
        )

        await state.clear()

        await message.answer(
            "❌ Не удалось добавить бота. "
            "Проверьте настройки и попробуйте позже."
        )


@router.message(F.text == "/cancel")
async def cancel_add_bot(
    message: Message,
    state: FSMContext
):
    if not await check_access(message.from_user.id):
        return

    if await state.get_state() is None:
        return

    await state.clear()

    await message.answer(
        "❎ Добавление бота отменено.",
        reply_markup=bots_menu()
    )


@router.callback_query(F.data == "back_main")
async def back_main(
    callback: CallbackQuery,
    state: FSMContext
):
    if not await check_access(callback.from_user.id):
        await callback.answer(
            "⛔ Нет доступа!",
            show_alert=True
        )
        return

    await state.clear()

    from main import main_menu

    await callback.message.edit_text(
        "🤖 <b>PoderBot</b>\n\nВыберите нужный раздел:",
        reply_markup=main_menu(),
        parse_mode="HTML"
    )

    await callback.answer()
