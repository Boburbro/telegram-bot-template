from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from data.models import Channel
from loader import l10n

def admin_home_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton(l10n.t("admin_channels_btn")), KeyboardButton(l10n.t("admin_admins_btn")))
    return markup

def admins_keyboard(admins: list):
    markup = InlineKeyboardMarkup(row_width=1)
    for admin in admins:
        # admin is likely a User object or Admin object joined with User
        name = admin.name if hasattr(admin, 'name') else f"ID: {admin.user_id}"
        markup.add(
            InlineKeyboardButton(text=f"{name} 🗑", callback_data=f"del_admin:{admin.user_id}")
        )
    markup.add(InlineKeyboardButton(text=l10n.t("btn_add_admin"), callback_data="add_admin_invite"))
    return markup

def approve_admin_keyboard(user_id):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(text=l10n.t("btn_approve"), callback_data=f"approve_admin:{user_id}"),
        InlineKeyboardButton(text=l10n.t("btn_reject"), callback_data=f"reject_admin:{user_id}")
    )
    return markup

def channels_keyboard(channels: list[Channel]):
    markup = InlineKeyboardMarkup(row_width=1)
    for channel in channels:
        markup.add(
            InlineKeyboardButton(text=f"{channel.title}", callback_data=f"view_channel:{channel.id}")
        )
    markup.add(InlineKeyboardButton(text=l10n.t("add_channel_btn"), callback_data="add_channel"))
    return markup

def manage_channel_keyboard(channel_id):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(text=l10n.t("btn_rename"), callback_data=f"rename_channel:{channel_id}"),
        InlineKeyboardButton(text=l10n.t("btn_delete"), callback_data=f"confirm_del_channel:{channel_id}")
    )
    markup.add(InlineKeyboardButton(text=l10n.t("btn_back"), callback_data="back_to_channels"))
    return markup

def confirm_delete_keyboard(channel_id):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(text=l10n.t("btn_yes"), callback_data=f"del_channel:{channel_id}"),
        InlineKeyboardButton(text=l10n.t("btn_no"), callback_data=f"view_channel:{channel_id}")
    )
    return markup

def confirm_delete_admin_keyboard(admin_id):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(text=l10n.t("btn_yes"), callback_data=f"confirm_del_admin:{admin_id}"),
        InlineKeyboardButton(text=l10n.t("btn_no"), callback_data="back_to_admins")
    )
    return markup
