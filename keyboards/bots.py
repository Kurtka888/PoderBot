from aiogram.utils.keyboard import InlineKeyboardBuilder


def bots_menu():
    builder = InlineKeyboardBuilder()

    builder.button(
        text="➕ Добавить бота",
        callback_data="add_bot"
    )

    builder.button(
        text="📋 Список ботов",
        callback_data="list_bots"
    )

    builder.button(
        text="⬅️ Главное меню",
        callback_data="back_main"
    )

    builder.adjust(1)

    return builder.as_markup()
