from aiogram.utils.keyboard import InlineKeyboardBuilder


def request_keyboard(user_id: int):
    builder = InlineKeyboardBuilder()

    builder.button(
        text="📥 Взять обращение",
        callback_data=f"request_take:{user_id}"
    )

    builder.button(
        text="👤 Мои обращения",
        callback_data="request_my"
    )

    builder.button(
        text="🔄 Передать коллеге",
        callback_data=f"request_transfer:{user_id}"
    )

    builder.button(
        text="🔓 Освободить пользователя",
        callback_data=f"request_release:{user_id}"
    )

    builder.adjust(1)

    return builder.as_markup()


def request_cancel_keyboard():
    builder = InlineKeyboardBuilder()

    builder.button(
        text="❌ Отмена",
        callback_data="request_cancel"
    )

    return builder.as_markup()
