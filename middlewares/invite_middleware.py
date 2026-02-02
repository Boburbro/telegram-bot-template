from telebot.asyncio_handler_backends import BaseMiddleware, CancelUpdate
from loader import bot, l10n
from keyboards.admin_keyboards import approve_admin_keyboard

class InviteMiddleware(BaseMiddleware):
    def __init__(self):
        self.update_types = ['message']

    async def pre_process(self, message, data):
        # Only check private messages with text starting with /start admin_invite_
        if message.chat.type != 'private' or not message.text:
            return

        args = message.text.split()
        if len(args) > 1 and args[1].startswith("admin_invite_"):
            try:
                inviter_id = int(args[1].split("_")[2])
                user = message.from_user
                
                # Prepare info
                caption = l10n.t("admin_request_received", name=user.full_name, username=user.username, id=user.id)
                
                # Get profile photo
                photos = await bot.get_user_profile_photos(user.id, limit=1)
                if photos.total_count > 0:
                    photo_id = photos.photos[0][-1].file_id # Largest size
                    await bot.send_photo(inviter_id, photo_id, caption=caption, reply_markup=approve_admin_keyboard(user.id))
                else:
                     await bot.send_message(inviter_id, caption, reply_markup=approve_admin_keyboard(user.id))
                
                await bot.send_message(message.chat.id, l10n.t("admin_request_sent"))
            except Exception as e:
                print(f"Error in invite middleware: {e}")
            
            # Stop further processing (e.g. subscription check)
            return CancelUpdate()

    async def post_process(self, message, data, exception):
        pass

bot.setup_middleware(InviteMiddleware())
