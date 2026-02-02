from loader import bot, l10n
from telebot.types import Message, CallbackQuery
from keyboards.admin_keyboards import admins_keyboard, approve_admin_keyboard, confirm_delete_admin_keyboard
from data.database import async_session
from data.models import Admin, User
from sqlalchemy.future import select
from sqlalchemy import delete
from utils.admin_utils import is_user_admin

@bot.message_handler(func=lambda m: m.text == l10n.t("admin_admins_btn"))
async def admin_admins_handler(message: Message):
    if not await is_user_admin(message.from_user.id):
        return

    async with async_session() as session:
        # Join Admin with User to get names
        result = await session.execute(select(User).join(Admin, User.user_id == Admin.user_id))
        admins = result.scalars().all()
    
    await bot.send_message(message.chat.id, l10n.t("admins_list"), reply_markup=admins_keyboard(admins))

@bot.callback_query_handler(func=lambda call: call.data == "add_admin_invite")
async def add_admin_invite_callback(call: CallbackQuery):
    # Generate deep link
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start=admin_invite_{call.from_user.id}"
    
    await bot.send_message(call.message.chat.id, l10n.t("admin_invite_text", link=link), parse_mode="Markdown")
    await bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("del_admin:"))
async def ask_delete_admin_callback(call: CallbackQuery):
    admin_id = int(call.data.split(":")[1])
    
    if admin_id == call.from_user.id:
        await bot.answer_callback_query(call.id, l10n.t("msg_self_delete_error"), show_alert=True)
        return

    await bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=l10n.t("confirm_delete_admin"),
        reply_markup=confirm_delete_admin_keyboard(admin_id)
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith("confirm_del_admin:"))
async def confirm_delete_admin_callback(call: CallbackQuery):
    admin_id = int(call.data.split(":")[1])
    
    async with async_session() as session:
        await session.execute(delete(Admin).where(Admin.user_id == admin_id))
        await session.commit()
    
    await bot.answer_callback_query(call.id, l10n.t("admin_deleted"))
    
    # Refresh list
    msg = call.message
    msg.from_user = call.from_user 
    await admin_admins_handler(msg)

@bot.callback_query_handler(func=lambda call: call.data == "back_to_admins")
async def back_to_admins_callback(call: CallbackQuery):
    await bot.delete_message(call.message.chat.id, call.message.message_id)
    msg = call.message
    msg.from_user = call.from_user
    await admin_admins_handler(msg)

@bot.callback_query_handler(func=lambda call: call.data.startswith("approve_admin:"))
async def approve_admin_callback(call: CallbackQuery):
    new_admin_id = int(call.data.split(":")[1])
    
    async with async_session() as session:
        # Check if already exists
        exists = await session.execute(select(Admin).where(Admin.user_id == new_admin_id))
        if not exists.scalar_one_or_none():
            new_admin = Admin(user_id=new_admin_id)
            session.add(new_admin)
            await session.commit()
    
    await bot.edit_message_caption(chat_id=call.message.chat.id, message_id=call.message.message_id, caption=l10n.t("admin_approved"))
    try:
        await bot.send_message(new_admin_id, l10n.t("you_are_now_admin"))
    except:
        pass

@bot.callback_query_handler(func=lambda call: call.data.startswith("reject_admin:"))
async def reject_admin_callback(call: CallbackQuery):
    new_admin_id = int(call.data.split(":")[1])
    await bot.edit_message_caption(chat_id=call.message.chat.id, message_id=call.message.message_id, caption=l10n.t("admin_rejected"))
    try:
        await bot.send_message(new_admin_id, l10n.t("admin_rejected"))
    except:
        pass
