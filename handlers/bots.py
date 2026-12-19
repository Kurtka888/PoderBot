from aiogram import Router, F
from aiogram.types import CallbackQuery

from config import OWNER_ID
from keyboards.bots import bots_menu
from services.bot_manager import get_child_bots

router = Router()

async def check_access(callback: CallbackQuery):
if OWNER_ID is None or callback.from_user.id != OWNER_ID:
await callback.answer(
"⛔ У вас нет доступа!",
show_alert=True
)
return False

return True

@router.callback_query(F.data == "my_bots")
async def open_bots(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.message.edit_text(
    "🤖 <b>Управление ботами</b>\n\n"
    "Выберите действие:",
    reply_markup=bots_menu(),
    parse_mode="HTML"
)

await callback.answer()

@router.callback_query(F.data == "list_bots")
async def list_bots(callback: CallbackQuery):
if not await check_access(callback):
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
            f"Название: {name}\n"
            f"Username: @{username}\n"
            f"Статус: {status}\n\n"
        )

await callback.message.edit_text(
    text,
    reply_markup=bots_menu(),
    parse_mode="HTML"
)

await callback.answer()

@router.callback_query(F.data == "add_bot")
async def add_bot_start(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.answer(
    "Добавление бота подготовим следующим шагом.",
    show_alert=True
)

@router.callback_query(F.data == "back_main")
async def back_main(callback: CallbackQuery):
if not await check_access(callback):
return

from main import main_menu

await callback.message.edit_text(
    "🤖 <b>PoderBot</b>\n\n"
    "Выберите нужный раздел:",
    reply_markup=main_menu(),
    parse_mode="HTML"
)

await callback.answer()
