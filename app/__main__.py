import asyncio
import logging
import sys
from aiogram import Bot
from .bot import create_dispatcher
from .config import Settings
from .db import OrderRepository

async def run(settings: Settings):
    bot = Bot(settings.bot_token)
    dispatcher = create_dispatcher(OrderRepository(settings.db_path), settings.admins)
    try: await dispatcher.start_polling(bot)
    finally: await bot.session.close()

def main():
    logging.basicConfig(level=logging.INFO)
    try: settings = Settings()
    except Exception as error:
        print(f"Configuration error: {error}", file=sys.stderr); raise SystemExit(2)
    if "--check-config" in sys.argv:
        print("Configuration OK"); return
    asyncio.run(run(settings))

if __name__ == "__main__": main()
