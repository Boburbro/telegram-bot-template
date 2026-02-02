from telebot.asyncio_handler_backends import BaseMiddleware, CancelUpdate
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.future import select
from data.database import async_session
from data.models import Channel
from utils.subscription import check_subscription
from loader import bot, l10n

class SubscriptionMiddleware(BaseMiddleware):
    def __init__(self):
        self.update_types = ['message', 'callback_query']

    async def pre_process(self, message, data):
        user_id = None
        if message.from_user:
            user_id = message.from_user.id
            
        if not user_id:
            return

        is_check_callback = False
        if getattr(message, 'data', '') == 'check_subs':
            is_check_callback = True

        async with async_session() as session:
            result = await session.execute(select(Channel))
            channels = result.scalars().all()

        if not channels:
            return

        missing_channels = []
        for channel in channels:
            status = await check_subscription(user_id, channel)
            if not status:
                missing_channels.append(channel)

        if not missing_channels:
            return 

        markup = InlineKeyboardMarkup(row_width=1)
        for ch in missing_channels:
            markup.add(InlineKeyboardButton(text=f"➕ {ch.title}", url=ch.link))
        
        markup.add(InlineKeyboardButton(text=l10n.t("subscribe_check_btn"), callback_data="check_subs"))

        if is_check_callback:
            try:
                await bot.edit_message_reply_markup(
                    chat_id=message.message.chat.id,
                    message_id=message.message.message_id,
                    reply_markup=markup
                )
                await bot.answer_callback_query(message.id, text=l10n.t("not_subscribed_alert"), show_alert=True)
            except Exception:
                pass
            return CancelUpdate()
        else:
            try:
                await bot.send_message(
                    chat_id=user_id,
                    text=l10n.t("subscribe_required_text"),
                    reply_markup=markup
                )
            except Exception:
                pass
            return CancelUpdate()

    async def post_process(self, message, data, exception):
        pass

bot.setup_middleware(SubscriptionMiddleware())
