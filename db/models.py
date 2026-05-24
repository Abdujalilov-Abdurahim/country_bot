from db.database import db
import logging

logger = logging.getLogger(__name__)


CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id          SERIAL PRIMARY KEY,
    telegram_id BIGINT      NOT NULL UNIQUE,
    username    VARCHAR(64),
    full_name   VARCHAR(128),
    is_admin    BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

CREATE_COUNTRY_CACHE = """
CREATE TABLE IF NOT EXISTS country_cache (
    id         SERIAL PRIMARY KEY,
    country    VARCHAR(128) NOT NULL,
    topic      VARCHAR(64)  NOT NULL DEFAULT 'overview',
    answer     TEXT         NOT NULL,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    UNIQUE (country, topic)
);
"""

CREATE_SEARCH_HISTORY = """
CREATE TABLE IF NOT EXISTS search_history (
    id         SERIAL PRIMARY KEY,
    user_id    BIGINT       NOT NULL REFERENCES users(telegram_id),
    country    VARCHAR(128) NOT NULL,
    topic      VARCHAR(64)  NOT NULL DEFAULT 'overview',
    created_at TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);
"""

CREATE_SUBSCRIBERS = """
CREATE TABLE IF NOT EXISTS subscribers (
    id         SERIAL PRIMARY KEY,
    user_id    BIGINT      NOT NULL REFERENCES users(telegram_id) UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""

# Tezroq qidirish uchun indekslar
CREATE_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_cache_country_topic
    ON country_cache (country, topic);

CREATE INDEX IF NOT EXISTS idx_history_user
    ON search_history (user_id);

CREATE INDEX IF NOT EXISTS idx_history_country
    ON search_history (country);
"""


async def create_tables() -> None:
    """Barcha jadvallar va indekslarni yaratish."""
    for sql in (
        CREATE_USERS,
        CREATE_COUNTRY_CACHE,
        CREATE_SEARCH_HISTORY,
        CREATE_SUBSCRIBERS,
        CREATE_INDEXES,
    ):
        await db.execute(sql)
    logger.info("Jadvallar tayyor ✅")