"""Database connection and sessions.

- `engine` is the single connection pool for the whole app.
- `SessionLocal` makes Session objects; a Session is one unit of work
  (queries + changes that get committed or rolled back together).
- `get_db` is a FastAPI dependency: one Session per request, always closed.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.config import get_settings

engine = create_engine(
    get_settings().database_url,
    # Test each pooled connection before use, so a dropped connection
    # (e.g. Neon pausing when idle) is replaced instead of failing a request.
    pool_pre_ping=True,
    # Give up on a new connection after 5 s, so /health reports "down"
    # quickly instead of hanging when the database is unreachable.
    connect_args={"connect_timeout": 5},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """Open a Session for one request and close it when the request ends."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_database() -> bool:
    """Return True if the database answers a trivial query."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
