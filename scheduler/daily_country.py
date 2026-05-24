import logging

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from config import config
from db import get_all_subscribers
from services.gemini import get_daily_country

logger = logging.getLogger(__name__)


async def send_daily_country(bot: Bot) -> None:
    """Barcha obunachilarga kun davlatini yuborish."""
    subscribers = await get_all_subscribers()
    if not subscribers:
        logger.info("Obunachi yo'q, kun davlati yuborilmadi.")
        return

    logger.info("Kun davlati %d obunachiga yuborilmoqda…", len(subscribers))
    text = await get_daily_country()
    header = "🌅 *Kun davlati*\n\n"

    success, failed = 0, 0
    for user_id in subscribers:
        try:
            await bot.send_message(
                chat_id=user_id,
                text=header + text,
                parse_mode="Markdown",
            )
            success += 1
        except Exception as exc:
            # Foydalanuvchi botni bloklagan bo'lishi mumkin
            logger.warning("user_id=%d ga yuborilmadi: %s", user_id, exc)
            failed += 1

    logger.info(
        "Kun davlati yuborildi: %d muvaffaqiyatli, %d muvaffaqiyatsiz.",
        success, failed,
    )


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    """
    Schedulerni sozlash va qaytarish.
    bot.py da start event da chaqiriladi.
    """
    scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")

    scheduler.add_job(
        send_daily_country,
        trigger=CronTrigger(
            hour=config.DAILY_HOUR,
            minute=config.DAILY_MINUTE,
            timezone="Asia/Tashkent",
        ),
        kwargs={"bot": bot},
        id="daily_country",
        replace_existing=True,
    )

    logger.info(
        "Kun davlati scheduler sozlandi: har kuni %02d:%02d (Toshkent vaqti).",
        config.DAILY_HOUR,
        config.DAILY_MINUTE,
    )
    return scheduler