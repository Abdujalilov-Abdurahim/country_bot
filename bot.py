import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import config
from db.database import db
from db.models import create_tables
from handlers import start_router, country_router, map_router, admin_router
from scheduler import setup_scheduler

logging.basicConfig(
    format="%(asctime)s | %(levelname)-8s | %(name)s — %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot) -> None:
    """Bot ishga tushganda bajariladigan amallar."""
    await db.connect()
    await create_tables()

    scheduler = setup_scheduler(bot)
    scheduler.start()

    me = await bot.get_me()
    logger.info("Bot ishga tushdi: @%s", me.username)


async def on_shutdown(bot: Bot) -> None:
    """Bot to'xtaganda bajariladigan amallar."""
    await db.disconnect()
    logger.info("Bot to'xtatildi.")


async def main() -> None:
    bot = Bot(
        token=config.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher()

    # Routerlarni ulash (tartib muhim: admin > start > map > country)
    dp.include_router(admin_router)
    dp.include_router(start_router)
    dp.include_router(map_router)
    dp.include_router(country_router)

    # Lifecycle hooklar
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    await dp.start_polling(bot, allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    asyncio.run(main())