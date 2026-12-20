from aiogram.utils.keyboard import InlineKeyboardBuilder


def admins_menu():
    builder = InlineKeyboardBuilder()

    builder.button(
        text="➕ Добавить администратора",
        callback_data="admin_add"
    )

    builder.button(
        text="👥 Список администраторов",
        callback_data="admin_list"
    )

    builder.button(
        text="🗑 Удалить администратора",
        callback_data="admin_remove"
    )

    builder.button(
        text="⬅️ Назад",
        callback_data="main_menu"
    )

    builder.adjust(1)

    return builder.as_markup()


def admin_cancel_keyboard():
    builder = InlineKeyboardBuilder()

    builder.button(
        text="❌ Отмена",
        callback_data="admin_cancel"
    )

    return builder.as_markup()
