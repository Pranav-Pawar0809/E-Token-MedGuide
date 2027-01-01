"""SQLAlchemy foundation; importing this module does not contact MySQL."""

from collections.abc import Generator

from sqlalchemy import URL, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import Settings, settings


def build_database_url(config: Settings) -> URL:
    """Pass the raw secret to URL.create so special characters stay intact.

    Never log this URL with hide_password=False or log its password attribute.
    """
    return URL.create(
        drivername="mysql+pymysql",
        username=config.DB_USER,
        password=config.DB_PASSWORD.get_secret_value(),
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        query={"charset": "utf8mb4"},
    )


engine = create_engine(
    build_database_url(settings),
    pool_pre_ping=True,
    echo=False,
    hide_parameters=True,
    connect_args={"connect_timeout": 5, "read_timeout": 5, "write_timeout": 5},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Shared base for future models; no tables are defined or created here."""


def get_db() -> Generator[Session, None, None]:
    """Yield one session and always close it, including on request failure.

    Callers own commits. Closing rolls back any unfinished transaction and
    returns the connection to the pool.
    """
    with SessionLocal() as session:
        yield session


def check_database_connection() -> bool:
    """Execute a read-only probe, returning False without logging credentials.

    This deliberately never creates a missing database or any tables.
    """
    try:
        with engine.connect() as connection:
            return connection.execute(text("SELECT 1")).scalar_one() == 1
    except (SQLAlchemyError, RuntimeError):
        # PyMySQL raises RuntimeError if an authentication extra is required.
        return False
