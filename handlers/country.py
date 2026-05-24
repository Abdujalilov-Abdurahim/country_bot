import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from db import get_or_create_user, get_cache, save_cache, save_search
from services.gemini import get_overview, get_topic_info

logger = logging.getLogger(__name__)
router = Router()

# ── Mavzular ─────────────────────────────────────────────────────────────────

TOPICS: dict[str, str] = {
    "🌍 Geografiya":  "geografiyasi va tabiiy landshafti",
    "🏛️ Tarix":       "tarixi va tarixiy voqealari",
    "💰 Iqtisodiyot": "iqtisodiyoti, YaIM va asosiy sanoat tarmoqlari",
    "🎭 Madaniyat":   "madaniyati, urf-odatlari va oshxonasi",
    "🏛️ Boshqaruv":   "davlat boshqaruvi va siyosiy tuzumi",
    "👥 Demografiya": "aholisi, etnik guruhlari va tillari",
    "🌤️ Iqlim":       "iqlimi va ob-havo sharoitlari",
    "✈️ Turizm":      "mashhur turistik joylari va sayohat maslahatlari",
}


def topic_keyboard(country: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for label in TOPICS:
        builder.button(text=label, callback_data=f"topic:{country}:{label}")
    # Xarita tugmasi
    builder.button(text="🗺️ Xaritada ko'rish", callback_data=f"map:{country}")
    builder.adjust(2)
    return builder.as_markup()


# ── Yordamchi: kesh → Gemini ──────────────────────────────────────────────────

async def fetch_answer(country: str, topic: str, user_id: int) -> str:
    """Avval keshdan izlaydi, topilmasa Geminidan so'raydi."""
    cached = await get_cache(country, topic)
    if cached:
        return cached

    if topic == "overview":
        answer = await get_overview(country)
    else:
        answer = await get_topic_info(country, TOPICS[topic])

    await save_cache(country, topic, answer)
    await save_search(user_id, country, topic)
    return answer


# ── /davlat <nom> ─────────────────────────────────────────────────────────────

@router.message(Command("davlat"))
async def cmd_davlat(message: Message) -> None:
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer(
            "⚠️ Davlat nomini kiriting\\.\nMisol: `/davlat Germaniya`",
            parse_mode="MarkdownV2",
        )
        return
    await send_overview(message, args[1].strip())


# ── Oddiy matn → davlat nomi ──────────────────────────────────────────────────

@router.message(F.text)
async def handle_text(message: Message) -> None:
    await get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        full_name=message.from_user.full_name,
    )
    await send_overview(message, message.text.strip())


# ── Umumiy ma'lumot ───────────────────────────────────────────────────────────

async def send_overview(message: Message, country: str) -> None:
    waiting = await message.answer(
        f"🔍 *{country}* haqida ma'lumot qidirilmoqda…",
        parse_mode="Markdown",
    )
    answer = await fetch_answer(country, "overview", message.from_user.id)
    await waiting.delete()
    await message.answer(
        f"🌍 *{country}*\n\n{answer}\n\n_Batafsil ma'lumot uchun mavzuni tanlang:_",
        parse_mode="Markdown",
        reply_markup=topic_keyboard(country),
    )


# ── Mavzu tugmasi ─────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("topic:"))
async def handle_topic(callback: CallbackQuery) -> None:
    await callback.answer()

    # "topic:Yaponiya:🌍 Geografiya"
    _, country, label = callback.data.split(":", 2)
    topic_desc = TOPICS.get(label, label)

    waiting = await callback.message.answer(
        f"⏳ *{country}* — *{label}* bo'yicha ma'lumot yuklanmoqda…",
        parse_mode="Markdown",
    )
    answer = await fetch_answer(country, label, callback.from_user.id)
    await waiting.delete()
    await callback.message.answer(
        f"{label} — *{country}*\n\n{answer}",
        parse_mode="Markdown",
        reply_markup=topic_keyboard(country),
    )