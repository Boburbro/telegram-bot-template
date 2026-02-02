from loader import bot 
import asyncio
import middlewares
import filters
import handlers
import utils
from telebot.asyncio_filters import StateFilter

bot.add_custom_filter(StateFilter(bot))

async def main():
    from utils.db_init import create_db_tables
    await create_db_tables()
    await bot.infinity_polling(skip_pending=True)

if __name__ == "__main__":
    asyncio.run(main())