from aiogram.fsm.state import State, StatesGroup

class AddMessageStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_text = State()
    waiting_for_photo = State()
    waiting_for_delay = State()

class EditMessageStates(StatesGroup):
    waiting_for_new_text = State()
    waiting_for_new_delay = State()