import logging
from datetime import datetime, timezone

from asyncpg import Record

from db.database import db

logger = logging.getLogger(__name__)


# ── Foydalanuvchilar ─────────────────────────────────────────────────────────

async def get_or_create_user(
    telegram_id: int,
    username: str | None,
    full_name: str | None,
) -> Record:
    """
    Foydalanuvchini topadi yoki yangisini yaratadi.
    Har safar username/full_name ni yangilaydi.
    """
    await db.execute(
        """
        INSERT INTO users (telegram_id, username, full_name)
        VALUES ($1, $2, $3)
        ON CONFLICT (telegram_id) DO UPDATE
            SET username  = EXCLUDED.username,
                full_name = EXCLUDED.full_name
        """,
        telegram_id, username, full_name,
    )
    return await db.fetchrow(
        "SELECT * FROM users WHERE telegram_id = $1", telegram_id
    )


async def is_admin(telegram_id: int) -> bool:
    """Foydalanuvchi admin ekanligini tekshirish."""
    val = await db.fetchval(
        "SELECT is_admin FROM users WHERE telegram_id = $1", telegram_id
    )
    return bool(val)


# ── Kesh ─────────────────────────────────────────────────────────────────────

async def get_cache(country: str, topic: str = "overview") -> str | None:
    """
    Keshdan javob qidirish.
    country nomini kichik harfga o'tkazib solishtiradi.
    """
    row = await db.fetchrow(
        """
        SELECT answer FROM country_cache
        WHERE LOWER(country) = LOWER($1)
          AND topic = $2
        """,
        country, topic,
    )
    if row:
        logger.info("Keshdan olindi: %s / %s", country, topic)
    return row["answer"] if row else None


async def save_cache(country: str, topic: str, answer: str) -> None:
    """Javobni keshga saqlash. Mavjud bo'lsa yangilaydi."""
    await db.execute(
        """
        INSERT INTO country_cache (country, topic, answer)
        VALUES ($1, $2, $3)
        ON CONFLICT (country, topic) DO UPDATE
            SET answer     = EXCLUDED.answer,
                created_at = NOW()
        """,
        country, topic, answer,
    )
    logger.info("Keshga saqlandi: %s / %s", country, topic)


# ── Qidiruv tarixi ────────────────────────────────────────────────────────────

async def save_search(user_id: int, country: str, topic: str = "overview") -> None:
    """Foydalanuvchi qidiruvini tarixga yozish."""
    await db.execute(
        """
        INSERT INTO search_history (user_id, country, topic)
        VALUES ($1, $2, $3)
        """,
        user_id, country, topic,
    )


# ── Obuna ────────────────────────────────────────────────────────────────────

async def add_subscriber(user_id: int) -> bool:
    """
    Foydalanuvchini kun davlati obunasiga qo'shish.
    Allaqachon obuna bo'lsa False qaytaradi.
    """
    try:
        await db.execute(
            "INSERT INTO subscribers (user_id) VALUES ($1)", user_id
        )
        return True
    except Exception:
        return False  # unique constraint — allaqachon obuna


async def remove_subscriber(user_id: int) -> bool:
    """Obunadan chiqish. Obuna bo'lmasa False qaytaradi."""
    result = await db.execute(
        "DELETE FROM subscribers WHERE user_id = $1", user_id
    )
    return result == "DELETE 1"


async def get_all_subscribers() -> list[int]:
    """Barcha obunachi user_id larini qaytaradi."""
    rows = await db.fetch("SELECT user_id FROM subscribers")
    return [row["user_id"] for row in rows]


# ── Statistika (admin uchun) ──────────────────────────────────────────────────

async def get_stats() -> dict:
    """Admin uchun umumiy statistika."""
    total_users = await db.fetchval("SELECT COUNT(*) FROM users")
    total_searches = await db.fetchval("SELECT COUNT(*) FROM search_history")
    total_cached = await db.fetchval("SELECT COUNT(*) FROM country_cache")
    total_subscribers = await db.fetchval("SELECT COUNT(*) FROM subscribers")

    # Eng ko'p qidirilgan 5 davlat
    top_countries = await db.fetch(
        """
        SELECT country, COUNT(*) AS cnt
        FROM search_history
        GROUP BY country
        ORDER BY cnt DESC
        LIMIT 5
        """
    )

    # Bugungi faol foydalanuvchilar
    today_active = await db.fetchval(
        """
        SELECT COUNT(DISTINCT user_id)
        FROM search_history
        WHERE created_at >= NOW() - INTERVAL '24 hours'
        """
    )

    return {
        "total_users": total_users,
        "total_searches": total_searches,
        "total_cached": total_cached,
        "total_subscribers": total_subscribers,
        "top_countries": [(r["country"], r["cnt"]) for r in top_countries],
        "today_active": today_active,
    }