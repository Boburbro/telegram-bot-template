from telebot.asyncio_handler_backends import State, StatesGroup

class AdminStates(StatesGroup):
    add_channel_id = State()
    confirm_channel = State()
    add_channel_title = State()
class AdminStates(StatesGroup):
    add_channel_id = State()
    confirm_channel = State()
    add_channel_title = State()
    add_channel_link = State()
    edit_channel_title = State()
