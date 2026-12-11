from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, enum_column
from app.models.enums import CheckStatus

if TYPE_CHECKING:
    from app.models.check_item import CheckItem
    from app.models.dining_table import DiningTable
    from app.models.employee import Employee
    from app.models.payment import Payment
    from app.models.ticket import Ticket


class Check(Base):
    """One guest bill on one table."""

    __tablename__ = "checks"
    __table_args__ = (
        # A table can have many checks over time, but only one OPEN at once.
        # A partial unique index: uniqueness only applies to rows WHERE status = 'OPEN'.
        Index(
            "uq_checks_one_open_per_table",
            "table_id",
            unique=True,
            postgresql_where=text("status = 'OPEN'"),
        ),
        CheckConstraint("subtotal_cents >= 0", name="subtotal_not_negative"),
        CheckConstraint("tax_cents >= 0", name="tax_not_negative"),
        CheckConstraint("tip_cents >= 0", name="tip_not_negative"),
        CheckConstraint("total_cents >= 0", name="total_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    table_id: Mapped[int] = mapped_column(ForeignKey("dining_tables.id"), index=True)
    server_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), index=True)
    status: Mapped[CheckStatus] = mapped_column(
        enum_column(CheckStatus, "status"), default=CheckStatus.OPEN, server_default="OPEN"
    )
    opened_at: Mapped[datetime] = mapped_column(server_default=func.now())
    printed_at: Mapped[datetime | None]
    closed_at: Mapped[datetime | None]
    # Totals are calculated by the server (services/), never sent by the browser.
    subtotal_cents: Mapped[int] = mapped_column(default=0, server_default="0")
    tax_cents: Mapped[int] = mapped_column(default=0, server_default="0")
    tip_cents: Mapped[int] = mapped_column(default=0, server_default="0")
    total_cents: Mapped[int] = mapped_column(default=0, server_default="0")

    table: Mapped["DiningTable"] = relationship(back_populates="checks")
    server: Mapped["Employee"] = relationship()
    items: Mapped[list["CheckItem"]] = relationship(back_populates="check")
    tickets: Mapped[list["Ticket"]] = relationship(back_populates="check")
    payments: Mapped[list["Payment"]] = relationship(back_populates="check")
