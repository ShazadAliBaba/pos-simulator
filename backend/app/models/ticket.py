from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, enum_column
from app.models.enums import Department, TicketStatus

if TYPE_CHECKING:
    from app.models.check import Check
    from app.models.check_item import CheckItem


class Ticket(Base):
    """One Send to one station. A Send with food plus desserts/drinks makes two tickets."""

    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    check_id: Mapped[int] = mapped_column(ForeignKey("checks.id"), index=True)
    department: Mapped[Department] = mapped_column(enum_column(Department, "department"))
    status: Mapped[TicketStatus] = mapped_column(
        enum_column(TicketStatus, "status"), default=TicketStatus.NEW, server_default="NEW"
    )
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    bumped_at: Mapped[datetime | None]

    check: Mapped["Check"] = relationship(back_populates="tickets")
    items: Mapped[list["CheckItem"]] = relationship(back_populates="ticket")
