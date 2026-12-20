from aiogram.fsm.state import State, StatesGroup


class AdminStates(StatesGroup):
    waiting_for_telegram_id = State()
    waiting_for_admin_tag = State()
    waiting_for_bot_id = State()
