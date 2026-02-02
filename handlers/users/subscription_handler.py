from loader import bot, l10n
from telebot.types import CallbackQuery

@bot.callback_query_handler(func=lambda call: call.data == "check_subs")
async def check_subs_handler(call: CallbackQuery):
    await bot.send_message(call.message.chat.id, l10n.t("greeting", name=call.from_user.first_name))
    try:
        await bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
    except Exception:
        pass
