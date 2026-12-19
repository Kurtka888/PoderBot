from aiogram import Router
from aiogram.types import Message

router = Router()

@router.message()
async def receive_user_message(message: Message):
if message.from_user.is_bot:
return

user = message.from_user

username = (
    f"@{user.username}"
    if user.username
    else "Отсутствует"
)

await message.answer(
    "✅ Ваше обращение получено!\n"
    "Ожидайте ответа администратора."
)

# Передача сообщения администраторам
# будет подключена следующим этапом.
