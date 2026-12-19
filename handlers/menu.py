from aiogram import Router, F
from aiogram.types import CallbackQuery

from config import OWNER_ID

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
async def my_bots_handler(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.message.edit_text(
    "🤖 <b>Мои боты</b>\n\n"
    "Здесь будет список подключённых ботов.\n"
    "Максимальное количество: 10.",
    parse_mode="HTML"
)
await callback.answer()

@router.callback_query(F.data == "statistics")
async def statistics_handler(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.message.edit_text(
    "📊 <b>Статистика</b>\n\n"
    "Здесь будет отображаться статистика платформы.",
    parse_mode="HTML"
)
await callback.answer()

@router.callback_query(F.data == "admins")
async def admins_handler(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.message.edit_text(
    "👥 <b>Администраторы</b>\n\n"
    "Здесь будет управление администраторами.",
    parse_mode="HTML"
)
await callback.answer()

@router.callback_query(F.data == "requests")
async def requests_handler(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.message.edit_text(
    "📥 <b>Обращения</b>\n\n"
    "Здесь будут отображаться обращения пользователей.",
    parse_mode="HTML"
)
await callback.answer()

@router.callback_query(F.data == "settings")
async def settings_handler(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.message.edit_text(
    "⚙️ <b>Настройки</b>\n\n"
    "Здесь будут настройки PoderBot.",
    parse_mode="HTML"
)
await callback.answer()

@router.callback_query(F.data == "logs")
async def logs_handler(callback: CallbackQuery):
if not await check_access(callback):
return

await callback.message.edit_text(
    "📋 <b>Журнал действий</b>\n\n"
    "Здесь будет история действий администраторов.",
    parse_mode="HTML"
)
await callback.answer()
