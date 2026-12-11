from datetime import datetime
from typing import Any

from sqlalchemy import ForeignKey, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Event(Base):
    """Log of everything that happens (login, order sent, ticket bumped, payment, close).

    Feeds the activity strip now and the health monitor later.
    """

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Free text like "order.sent" so new event types need no migration.
    type: Mapped[str] = mapped_column(String(50), index=True)
    check_id: Mapped[int | None] = mapped_column(ForeignKey("checks.id"), index=True)
    details: Mapped[dict[str, Any]] = mapped_column(
        default=dict, server_default=text("'{}'::jsonb")
    )
    duration_ms: Mapped[int | None]
    # Indexed because "recent events" sorts by it.
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), index=True)
