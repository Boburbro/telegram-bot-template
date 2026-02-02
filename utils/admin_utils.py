from data.config import ADMINS
from data.database import async_session
from data.models import Admin
from sqlalchemy.future import select

async def is_user_admin(user_id: int) -> bool:
    """
    Checks if a user is an admin via environment variable OR Admin table.
    """
    if str(user_id) in ADMINS:
        return True
    
    async with async_session() as session:
        result = await session.execute(select(Admin).where(Admin.user_id == user_id))
        admin = result.scalar_one_or_none()
        if admin:
            return True
            
    return False
