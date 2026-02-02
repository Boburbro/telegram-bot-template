from loader import bot, l10n
from telebot.types import Message
from keyboards.admin_keyboards import admin_home_keyboard, channels_keyboard
from data.database import async_session
from data.models import Channel
from sqlalchemy.future import select
from utils.admin_utils import is_user_admin

# Entry point: /help override
@bot.message_handler(commands=['help'])
async def admin_help_handler(message: Message):
    if await is_user_admin(message.from_user.id):
        await bot.send_message(message.chat.id, l10n.t("admin_panel"), reply_markup=admin_home_keyboard())
    else:
        await bot.send_message(message.chat.id, l10n.t("help"))

@bot.message_handler(func=lambda m: m.text == l10n.t("admin_channels_btn"))
async def admin_channels_handler(message: Message):
    if not await is_user_admin(message.from_user.id):
        return
    
    async with async_session() as session:
        result = await session.execute(select(Channel))
        channels = result.scalars().all()
    
    await bot.send_message(message.chat.id, l10n.t("channels_list"), reply_markup=channels_keyboard(channels))
