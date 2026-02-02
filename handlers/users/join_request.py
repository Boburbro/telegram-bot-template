from loader import bot
from sqlalchemy.future import select
from data.database import async_session
from data.models import JoinRequest

@bot.chat_join_request_handler()
async def join_request_handler(update):
    user_id = update.from_user.id
    channel_id = update.chat.id
    
    async with async_session() as session:
        # Check if already exists to avoid duplicates (optional, but good practice)
        result = await session.execute(
            select(JoinRequest).where(
                JoinRequest.user_id == user_id, 
                JoinRequest.channel_id == channel_id
            )
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            new_request = JoinRequest(user_id=user_id, channel_id=channel_id)
            session.add(new_request)
            try:
                await session.commit()
            except Exception as e:
                print(f"Error saving join request: {e}")
                await session.rollback()
