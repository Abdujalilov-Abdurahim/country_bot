import asyncio
import logging

import google.generativeai as genai

from config import config

genai.configure(api_key=config.GEMINI_API_KEY)
_model = genai.GenerativeModel("gemini-2.0-flash")

logger = logging.getLogger(__name__)

# ── Promptlar ────────────────────────────────────────────────────────────────

OVERVIEW_PROMPT = """
{country} davlati haqida qisqa va ma'lumotli umumiy sharh ber.
Quyidagilarni qamrab ol:
- Rasmiy nomi va poytaxti
- Aholisi va maydoni
- Rasmiy tili va valyutasi
- Qisqacha tarixi
- Iqtisodiyoti
- Bir qiziqarli fakt

O'zbek tilida yoz. Yengil emoji ishlatilsin. 350 so'zdan oshmasin.
""".strip()

TOPIC_PROMPT = """
{country} davlatining {topic} haqida batafsil ma'lumot ber.
Aniq bo'limlar, kerak bo'lsa ro'yxatlar va yengil emoji ishlatilsin.
O'zbek tilida yoz. 400 so'zdan oshmasin.
""".strip()

DAILY_PROMPT = """
Bugun "Kun davlati" uchun qiziqarli bir davlatni tanlang va u haqida quyidagilarni yoz:
- Davlat nomi va bayrog'i emoji
- Qisqacha tavsifi
- 3 ta qiziqarli fakt
- Bir mashhur taomi
- Bir mashhur joyi

O'zbek tilida yoz. Jozibali va qiziqarli uslubda. 300 so'zdan oshmasin.
""".strip()


# ── Asosiy funksiya ──────────────────────────────────────────────────────────

async def ask_gemini(prompt: str) -> str:
    """Geminiga so'rov yuborish (async)."""
    try:
        response = await asyncio.to_thread(_model.generate_content, prompt)
        return response.text
    except Exception as exc:
        logger.error("Gemini xatosi: %s", exc)
        return f"⚠️ Xatolik yuz berdi: {exc}"


async def get_overview(country: str) -> str:
    return await ask_gemini(OVERVIEW_PROMPT.format(country=country))


async def get_topic_info(country: str, topic: str) -> str:
    return await ask_gemini(TOPIC_PROMPT.format(country=country, topic=topic))


async def get_daily_country() -> str:
    return await ask_gemini(DAILY_PROMPT)