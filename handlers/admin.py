import logging

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from db import get_stats, is_admin

logger = logging.getLogger(__name__)
router = Router()


def admin_only(func):
    """Admin emaslar uchun rad etish dekoratori."""
    async def wrapper(message: Message, *args, **kwargs):
        if not await is_admin(message.from_user.id):
            await message.answer("⛔ Bu komanda faqat adminlar uchun.")
            return
        return await func(message, *args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


@router.message(Command("stat", "statistika"))
@admin_only
async def cmd_stats(message: Message) -> None:
    stats = await get_stats()

    top = "\n".join(
        f"  {i+1}\\. {country} — {cnt} marta"
        for i, (country, cnt) in enumerate(stats["top_countries"])
    ) or "  Ma'lumot yo'q"

    await message.answer(
        "📊 *Bot statistikasi*\n\n"
        f"👥 Jami foydalanuvchilar: *{stats['total_users']}*\n"
        f"🔍 Jami qidiruvlar: *{stats['total_searches']}*\n"
        f"💾 Keshdagi davlatlar: *{stats['total_cached']}*\n"
        f"🔔 Obunachilari: *{stats['total_subscribers']}*\n"
        f"📅 Bugun faol: *{stats['today_active']}*\n\n"
        f"🏆 *Eng ko'p qidirilgan davlatlar:*\n{top}",
        parse_mode="MarkdownV2",
    )


@router.message(Command("admin"))
@admin_only
async def cmd_admin_help(message: Message) -> None:
    await message.answer(
        "🔧 *Admin komandalari:*\n\n"
        "• /stat — bot statistikasi\n"
        "• /admin — ushbu yordam\n\n"
        "_Admin qo'shish uchun PostgreSQL da_ `is_admin = TRUE` _qilib belgilang:_\n"
        "`UPDATE users SET is_admin = TRUE WHERE telegram_id = <id>;`",
        parse_mode="Markdown",
    )