import os
from dataclasses import dataclass
from typing import Optional

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError


@dataclass(frozen=True)
class DBConfig:
    host: str
    name: str
    user: str
    password: str
    port: int

    @staticmethod
    def from_env() -> "DBConfig":
        return DBConfig(
            host=os.getenv("DB_HOST", "localhost"),
            name=os.getenv("DB_NAME", "postgres"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASS", "postgres"),
            port=int(os.getenv("DB_PORT", "5432")),
        )

    def sqlalchemy_url(self) -> str:
        # psycopg3 driver: postgresql+psycopg
        return f"postgresql+psycopg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


def try_create_engine_and_sessionmaker() -> tuple[Optional[object], Optional[sessionmaker], Optional[str]]:
    """
    Returns (engine, SessionLocal, error_message).
    If connection fails, engine/session are None and error_message is set.
    """
    cfg = DBConfig.from_env()
    url = cfg.sqlalchemy_url()

    try:
        engine = create_engine(
            url,
            pool_pre_ping=True,   # helps detect stale connections
            future=True,
        )

        # Verify connectivity *now* (before server starts serving requests)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1;"))

        SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
        return engine, SessionLocal, None

    except OperationalError as e:
        return None, None, f"DB connection failed: {e}"
    except Exception as e:
        return None, None, f"Unexpected DB error: {e}"
