import logging

from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from db import get_or_create_user, add_subscriber, remove_subscriber

logger = logging.getLogger(__name__)
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
    )
    await message.answer(
        "🌐 *Davlatlar haqida ma'lumot boti*\n\n"
        "Men dunyadagi istalgan davlat haqida ma'lumot bera olaman\\!\n\n"
        "Shunchaki davlat nomini yozing \\(masalan: `Yaponiya`\\) va men umumiy ma'lumot beraman\\.\n\n"
        "📌 *Komandalar:*\n"
        "• /davlat `<nom>` — to'liq ma'lumot\n"
        "• /xarita `<nom>` — davlat xaritasi\n"
        "• /obuna — kun davlatiga obuna bo'lish\n"
        "• /bekor — obunani bekor qilish\n"
        "• /yordam — yo'riqnoma",
        parse_mode="MarkdownV2",
    )


@router.message(Command("yordam", "help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "📖 *Botdan foydalanish yo'riqnomasi*\n\n"
        "1️⃣ Davlat nomini yozing — umumiy ma'lumot olasiz\\.\n"
        "2️⃣ `/davlat <nom>` — batafsil ma'lumot\\.\n"
        "3️⃣ `/xarita <nom>` — davlatning joylashuvini xaritada ko'rish\\.\n"
        "4️⃣ `/obuna` — har kuni soat 9:00 da yangi davlat haqida ma'lumot olish\\.\n"
        "5️⃣ Mavzu tugmalarini bosib chuqurroq o'rganing\\.\n\n"
        "📝 *Misollar:*\n"
        "• `Fransiya`\n"
        "• `/davlat Braziliya`\n"
        "• `/xarita Yaponiya`",
        parse_mode="MarkdownV2",
    )


@router.message(Command("obuna"))
async def cmd_subscribe(message: Message) -> None:
    await get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
    )
    success = await add_subscriber(message.from_user.id)
    if success:
        await message.answer(
            "✅ Siz *kun davlati* xabarnomasiga obuna bo'ldingiz\\!\n"
            "Har kuni soat *09:00* da yangi davlat haqida ma'lumot olasiz\\.",
            parse_mode="MarkdownV2",
        )
    else:
        await message.answer("ℹ️ Siz allaqachon obuna bo'lgansiz\\.", parse_mode="MarkdownV2")


@router.message(Command("bekor"))
async def cmd_unsubscribe(message: Message) -> None:
    success = await remove_subscriber(message.from_user.id)
    if success:
        await message.answer("❌ Obuna bekor qilindi\\.", parse_mode="MarkdownV2")
    else:
        await message.answer("ℹ️ Siz obuna bo'lmagansiz\\.", parse_mode="MarkdownV2")