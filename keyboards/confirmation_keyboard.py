from telebot.types import ReplyKeyboardMarkup, KeyboardButton
from loader import l10n

def confirmation_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(KeyboardButton(l10n.t("btn_cancel")), KeyboardButton(l10n.t("btn_continue")))
    return markup
