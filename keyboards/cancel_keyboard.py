from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from loader import l10n

def cancel_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(KeyboardButton(l10n.t("btn_cancel")))
    return markup
