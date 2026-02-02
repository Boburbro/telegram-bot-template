from loader import bot
from data.database import async_session
from data.models import JoinRequest, Channel
from sqlalchemy.future import select

async def check_subscription(user_id: int, channel: Channel) -> bool:
    """
    Checks if a user is subscribed to a channel.
    Step 1: Local DB check (JoinRequest) for private channels.
    Step 2: API check (get_chat_member) for public/private channels.
    """
    
    # Step 1: Local Check (mostly for private channels pending approval or just requested)
    async with async_session() as session:
        result = await session.execute(
            select(JoinRequest).where(
                JoinRequest.user_id == user_id,
                JoinRequest.channel_id == channel.channel_id
            )
        )
        if result.scalar_one_or_none():
            return True

    # Step 2: API Check
    try:
        member = await bot.get_chat_member(chat_id=channel.channel_id, user_id=user_id)
        if member.status in ["creator", "administrator", "member"]:
            return True
    except Exception as e:
        # If bot cannot check (not admin, or channel deleted), we ignore strict requirement
        # as per user instruction "kanal chiqarilmay qo'yilaveriladi" (fail open/ignore)
        # However, for the purpose of "is subscribed", returning True lets them pass.
        # But if we return True, they pass without subscribing.
        # If we return False, they might get stuck if the channel is invalid.
        # User said: "agar localda yo'q bo'lsa va status olishda xaolik yuz bersa shunchal=ki kanal chiqarilmay qo'yilaveriladi"
        # This implies it shouldn't count as "missing". So we treat it as "subscribed" (or not missing).
        print(f"Error checking subscription for {channel.channel_id}: {e}")
        return True

    return False
