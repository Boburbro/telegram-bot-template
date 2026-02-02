from loader import bot, l10n
from telebot.types import Message, CallbackQuery, ReplyKeyboardRemove
from states.admin_states import AdminStates
from keyboards.admin_keyboards import admin_home_keyboard, channels_keyboard, manage_channel_keyboard, confirm_delete_keyboard
from data.database import async_session
from data.models import Channel
from sqlalchemy import delete
from sqlalchemy.future import select
from handlers.users.admin_panel import admin_channels_handler

from keyboards.cancel_keyboard import cancel_keyboard

@bot.callback_query_handler(func=lambda call: call.data == "add_channel")
async def add_channel_callback(call: CallbackQuery):
    await bot.delete_message(call.message.chat.id, call.message.message_id) 
    await bot.send_message(call.message.chat.id, l10n.t("send_channel_id"), reply_markup=cancel_keyboard())
    await bot.set_state(call.from_user.id, AdminStates.add_channel_id, call.message.chat.id)

from keyboards.confirmation_keyboard import confirmation_keyboard
from telebot.types import ReplyKeyboardMarkup, KeyboardButton

@bot.message_handler(state=AdminStates.add_channel_id)
async def process_channel_id(message: Message):
    if message.text == l10n.t("btn_cancel"):
        await bot.send_message(message.chat.id, l10n.t("action_cancelled"), reply_markup=admin_home_keyboard())
        await bot.delete_state(message.from_user.id, message.chat.id)
        # Show updated list
        await admin_channels_handler(message)
        return

    try:
        channel_id_text = message.text
        if not channel_id_text.startswith("-"):
             await bot.send_message(message.chat.id, l10n.t("id_must_be_negative"))
             return

        channel_id = int(channel_id_text)
        
        # Verify channel
        status_msg = await bot.send_message(message.chat.id, l10n.t("checking_channel"))
        try:
            chat = await bot.get_chat(channel_id)
            info = l10n.t("channel_info", title=chat.title, id=chat.id, type=chat.type)
            
            await bot.delete_message(message.chat.id, status_msg.message_id)
            await bot.send_message(message.chat.id, info, reply_markup=confirmation_keyboard())
            
            async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
                data['channel_id'] = channel_id
                data['fetched_title'] = chat.title # Optional: auto-fill suggestion?

            await bot.set_state(message.from_user.id, AdminStates.confirm_channel, message.chat.id)

        except Exception as e:
            await bot.delete_message(message.chat.id, status_msg.message_id)
            await bot.send_message(message.chat.id, l10n.t("bot_not_admin"))
            # Optionally reset state or let them try again?
            # Let them try ID again
            return

    except ValueError:
        await bot.send_message(message.chat.id, l10n.t("invalid_id"))

@bot.message_handler(state=AdminStates.confirm_channel)
async def process_confirm_channel(message: Message):
    if message.text == l10n.t("btn_cancel"):
        await bot.send_message(message.chat.id, l10n.t("action_cancelled"), reply_markup=admin_home_keyboard())
        await bot.delete_state(message.from_user.id, message.chat.id)
        return

    if message.text == l10n.t("btn_continue"):
        async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
            fetched_title = data.get('fetched_title')
        
        markup = ReplyKeyboardRemove()
        if fetched_title:
             markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
             markup.add(KeyboardButton(fetched_title))

        await bot.send_message(message.chat.id, l10n.t("send_channel_title"), reply_markup=markup)
        await bot.set_state(message.from_user.id, AdminStates.add_channel_title, message.chat.id)
    else:
        # Invalid input, show keyboard again
         await bot.send_message(message.chat.id, l10n.t("help"), reply_markup=confirmation_keyboard())

@bot.message_handler(state=AdminStates.add_channel_title)
async def process_channel_title(message: Message):
    async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        data['channel_title'] = message.text
    
    await bot.send_message(message.chat.id, l10n.t("send_channel_link"), reply_markup=ReplyKeyboardRemove())
    await bot.set_state(message.from_user.id, AdminStates.add_channel_link, message.chat.id)

@bot.message_handler(state=AdminStates.add_channel_link)
async def process_channel_link(message: Message):
    link = message.text
    async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        channel_id = data['channel_id']
        title = data['channel_title']
    
    try:
        async with async_session() as session:
            new_channel = Channel(channel_id=channel_id, title=title, link=link)
            session.add(new_channel)
            await session.commit()
        
        await bot.send_message(message.chat.id, l10n.t("channel_added"), reply_markup=admin_home_keyboard())
        await bot.delete_state(message.from_user.id, message.chat.id)
        # Show updated list
        await admin_channels_handler(message)

    except Exception as e:
        await bot.send_message(message.chat.id, l10n.t("error", error=str(e)))
        await bot.delete_state(message.from_user.id, message.chat.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("view_channel:"))
async def view_channel_callback(call: CallbackQuery):
    channel_id_pk = int(call.data.split(":")[1])
    async with async_session() as session:
        result = await session.execute(select(Channel).where(Channel.id == channel_id_pk))
        channel = result.scalar_one_or_none()
    
    if not channel:
        await bot.answer_callback_query(call.id, l10n.t("error", error="Channel not found"))
        return

    text = l10n.t("manage_channel_title", title=channel.title, id=channel.channel_id, link=channel.link)
    try:
        await bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=manage_channel_keyboard(channel_id_pk)
        )
    except Exception:
        pass

@bot.callback_query_handler(func=lambda call: call.data == "back_to_channels")
async def back_to_channels_callback(call: CallbackQuery):
    async with async_session() as session:
        result = await session.execute(select(Channel))
        channels = result.scalars().all()
    
    try:
        await bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=l10n.t("channels_list"),
            reply_markup=channels_keyboard(channels)
        )
    except Exception:
        pass

@bot.callback_query_handler(func=lambda call: call.data.startswith("confirm_del_channel:"))
async def confirm_delete_channel_callback(call: CallbackQuery):
    channel_id_pk = int(call.data.split(":")[1])
    try:
        await bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=l10n.t("confirm_delete"),
            reply_markup=confirm_delete_keyboard(channel_id_pk)
        )
    except Exception:
        pass

@bot.callback_query_handler(func=lambda call: call.data.startswith("del_channel:"))
async def delete_channel_callback(call: CallbackQuery):
    channel_id_pk = int(call.data.split(":")[1])
    
    async with async_session() as session:
        await session.execute(delete(Channel).where(Channel.id == channel_id_pk))
        await session.commit()
    
    await bot.answer_callback_query(call.id, l10n.t("channel_deleted"))
    # Go back to list
    await back_to_channels_callback(call)

@bot.callback_query_handler(func=lambda call: call.data.startswith("rename_channel:"))
async def rename_channel_callback(call: CallbackQuery):
    channel_id_pk = int(call.data.split(":")[1])
    
    await bot.delete_message(call.message.chat.id, call.message.message_id)
    await bot.send_message(call.message.chat.id, l10n.t("enter_new_name"), reply_markup=ReplyKeyboardRemove())
    
    await bot.set_state(call.from_user.id, AdminStates.edit_channel_title, call.message.chat.id)
    async with bot.retrieve_data(call.from_user.id, call.message.chat.id) as data:
        data['edit_channel_pk'] = channel_id_pk

@bot.message_handler(state=AdminStates.edit_channel_title)
async def process_new_channel_title(message: Message):
    new_title = message.text
    async with bot.retrieve_data(message.from_user.id, message.chat.id) as data:
        channel_id_pk = data['edit_channel_pk']
    
    async with async_session() as session:
        # We need to fetch and update
        result = await session.execute(select(Channel).where(Channel.id == channel_id_pk))
        channel = result.scalar_one_or_none()
        if channel:
            channel.title = new_title
            await session.commit()
            await bot.send_message(message.chat.id, l10n.t("name_updated"), reply_markup=admin_home_keyboard())
        else:
             await bot.send_message(message.chat.id, l10n.t("error", error="Channel not found"), reply_markup=admin_home_keyboard())

    await bot.delete_state(message.from_user.id, message.chat.id)
    # Return to list logic (simulated by sending command logic or list)
    await admin_channels_handler(message)
