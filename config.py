import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    TELEGRAM_BOT_TOKEN: str
    GEMINI_API_KEY: str
    DATABASE_URL: str
    # Kun davlati yuborish vaqti (24-soat, server vaqti)
    DAILY_HOUR: int = 9
    DAILY_MINUTE: int = 0

    @classmethod
    def from_env(cls) -> "Config":
        missing = []

        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            missing.append("TELEGRAM_BOT_TOKEN")

        gemini = os.getenv("GEMINI_API_KEY")
        if not gemini:
            missing.append("GEMINI_API_KEY")

        db_url = os.getenv("DATABASE_URL")
        if not db_url:
            missing.append("DATABASE_URL")

        if missing:
            raise ValueError(f".env faylida quyidagilar yo'q: {', '.join(missing)}")

        return cls(
            TELEGRAM_BOT_TOKEN=token,
            GEMINI_API_KEY=gemini,
            DATABASE_URL=db_url,
            DAILY_HOUR=int(os.getenv("DAILY_HOUR", "9")),
            DAILY_MINUTE=int(os.getenv("DAILY_MINUTE", "0")),
        )


# Global config obyekti
config = Config.from_env()