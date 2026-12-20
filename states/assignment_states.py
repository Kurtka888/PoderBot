from aiogram.fsm.state import State, StatesGroup


class AssignmentStates(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_admin_id = State()
    waiting_for_tag = State()
