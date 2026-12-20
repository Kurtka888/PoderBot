from aiogram import Router
from aiogram.types import Message

def create_child_router(bot_id: int):
router = Router()

@router.message()
async def receive_user_message(message: Message):
    if message.from_user is None:
        return

    if message.from_user.is_bot:
        return

    await message.answer(
        "✅ Ваше обращение получено!\n\n"
        "Ожидайте ответа администратора."
    )

return router
