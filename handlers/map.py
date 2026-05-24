import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import asyncio

logger = logging.getLogger(__name__)
router = Router()

_geolocator = Nominatim(user_agent="country_info_bot")


async def get_coordinates(country: str) -> tuple[float, float] | None:
    """Davlat nomidan koordinata olish (geopy)."""
    try:
        location = await asyncio.to_thread(
            _geolocator.geocode, country, language="uz", timeout=10
        )
        if location:
            return location.latitude, location.longitude
    except GeocoderTimedOut:
        logger.warning("Geocoder timeout: %s", country)
    return None


async def send_map(target: Message, country: str) -> None:
    """Xarita xabarini yuborish."""
    coords = await get_coordinates(country)
    if not coords:
        await target.answer(
            f"⚠️ *{country}* uchun koordinata topilmadi\\.\n"
            "Davlat nomini to'g'ri yozganingizni tekshiring\\.",
            parse_mode="MarkdownV2",
        )
        return

    lat, lon = coords
    await target.answer_location(latitude=lat, longitude=lon)
    await target.answer(f"📍 *{country}* ning joylashuvi", parse_mode="Markdown")


# ── /xarita <nom> ────────────────────────────────────────────────────────────

@router.message(Command("xarita"))
async def cmd_map(message: Message) -> None:
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer(
            "⚠️ Davlat nomini kiriting\\.\nMisol: `/xarita Yaponiya`",
            parse_mode="MarkdownV2",
        )
        return
    await send_map(message, args[1].strip())


# ── Tugma orqali xarita ───────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("map:"))
async def handle_map_button(callback: CallbackQuery) -> None:
    await callback.answer()
    country = callback.data.removeprefix("map:")
    await send_map(callback.message, country)