import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from .config import DATABASE_URL, REQUIRE_POSTGRES, SQLITE_FALLBACK_URL

logger = logging.getLogger("arkashine.db")


class Base(DeclarativeBase):
    pass


def _build_engine():
    target_url = DATABASE_URL
    if target_url.startswith("sqlite"):
        return create_engine(target_url, connect_args={"check_same_thread": False})

    pg_engine = create_engine(target_url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
    try:
        with pg_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Connected to PostgreSQL database.")
        return pg_engine
    except Exception as exc:
        pg_engine.dispose()
        if REQUIRE_POSTGRES:
            raise RuntimeError(f"PostgreSQL connection failed and REQUIRE_POSTGRES=true: {exc}") from exc
        logger.warning("PostgreSQL unavailable (%s). Using local SQLite fallback at %s", exc, SQLITE_FALLBACK_URL)
        return create_engine(SQLITE_FALLBACK_URL, connect_args={"check_same_thread": False})


engine = _build_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_active_dialect() -> str:
    return engine.dialect.name


def init_db() -> None:
    from . import models  # noqa: F401
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
