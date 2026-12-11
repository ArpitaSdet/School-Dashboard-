import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def normalize_database_url(raw_url: str | None) -> str:
    """Normalize PostgreSQL URLs (including Render postgres://) for SQLAlchemy + psycopg3."""
    if not raw_url:
        return "postgresql+psycopg://arkashine:arkashine123@localhost:5432/arkashine_sil"
    url = raw_url.strip()
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://"):]
    elif url.startswith("postgresql://") and "+psycopg" not in url:
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


DATABASE_URL: str = normalize_database_url(os.getenv("DATABASE_URL"))
REQUIRE_POSTGRES: bool = os.getenv("REQUIRE_POSTGRES", "false").lower() in ("1", "true", "yes")
SQLITE_FALLBACK_URL: str = f"sqlite:///{(BASE_DIR / 'arkashine_sil.db').as_posix()}"

JWT_SECRET: str = os.getenv("JWT_SECRET", "arkashine-sil-dev-secret-change-in-production")
JWT_EXPIRE_HOURS: int = int(os.getenv("JWT_EXPIRE_HOURS", "24"))

CORS_ORIGINS: list[str] = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:5174,http://127.0.0.1:5173,http://127.0.0.1:5174,https://arpitasdet.github.io",
    ).split(",")
    if origin.strip()
]
