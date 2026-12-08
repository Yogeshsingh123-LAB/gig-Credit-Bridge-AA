from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.core.logging import logger

# Create SQLAlchemy engine.
# Fails fast if the configured DATABASE_URL is unreachable unless ALLOW_SQLITE_FALLBACK=true in development.
db_url = settings.DATABASE_URL
engine_kwargs = {}

try:
    if db_url.startswith("sqlite"):
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        engine_kwargs["pool_pre_ping"] = True
    engine = create_engine(db_url, **engine_kwargs)
    with engine.connect() as conn:
        pass
except Exception as e:
    if settings.ALLOW_SQLITE_FALLBACK and settings.APP_ENV == "development":
        logger.warning(f"Configured DATABASE_URL unreachable ({e}); falling back to SQLite because ALLOW_SQLITE_FALLBACK=true.")
        db_url = "sqlite:///./credbridge_dev.db"
        engine_kwargs = {"connect_args": {"check_same_thread": False}}
        engine = create_engine(db_url, **engine_kwargs)
    else:
        raise RuntimeError(
            f"Failed to connect to configured DATABASE_URL: {e}. "
            "Verify database connectivity or set ALLOW_SQLITE_FALLBACK=true in development."
        ) from e


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency generator for FastAPI routes to manage per-request database sessions.
    Ensures every request receives a clean session that is closed upon completion.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
