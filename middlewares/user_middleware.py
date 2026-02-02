from telebot.asyncio_handler_backends import BaseMiddleware, CancelUpdate
from sqlalchemy.future import select
from sqlalchemy.exc import SQLAlchemyError
from data.database import async_session
from data.models import User

class UserMiddleware(BaseMiddleware):
    def __init__(self):
        self.update_types = ['message', 'callback_query']

    async def pre_process(self, message, data):
        user = message.from_user
        if not user:
            return

        async with async_session() as session:
            try:
                result = await session.execute(select(User).where(User.user_id == user.id))
                db_user = result.scalar_one_or_none()

                if db_user:
                    # Update existing user
                    changed = False
                    if db_user.name != user.full_name:
                        db_user.name = user.full_name
                        changed = True
                    if db_user.username != user.username:
                        db_user.username = user.username
                        changed = True
                    
                    if changed:
                         await session.commit()
                else:
                    # Create new user
                    new_user = User(
                        user_id=user.id,
                        name=user.full_name,
                        username=user.username,
                    )
                    session.add(new_user)
                    await session.commit()
            except SQLAlchemyError as e:
                await session.rollback()
                print(f"Database error in UserMiddleware: {e}")
            except Exception as e:
                print(f"Error in UserMiddleware: {e}")

    async def post_process(self, message, data, exception):
        pass

from loader import bot
bot.setup_middleware(UserMiddleware())
