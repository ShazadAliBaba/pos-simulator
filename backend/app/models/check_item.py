from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.check import Check
    from app.models.menu_item import MenuItem
    from app.models.ticket import Ticket


class CheckItem(Base):
    """One line on a check.

    unit_price_cents is copied from the menu when the item is added, so a later
    menu price change doesn't alter old bills. ticket_id stays empty until the
    item is sent.
    """

    __tablename__ = "check_items"
    __table_args__ = (
        CheckConstraint("quantity >= 1", name="quantity_positive"),
        CheckConstraint("unit_price_cents >= 0", name="unit_price_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    check_id: Mapped[int] = mapped_column(ForeignKey("checks.id"), index=True)
    menu_item_id: Mapped[int] = mapped_column(ForeignKey("menu_items.id"), index=True)
    quantity: Mapped[int] = mapped_column(default=1, server_default="1")
    unit_price_cents: Mapped[int]
    ticket_id: Mapped[int | None] = mapped_column(ForeignKey("tickets.id"), index=True)
    added_at: Mapped[datetime] = mapped_column(server_default=func.now())

    check: Mapped["Check"] = relationship(back_populates="items")
    menu_item: Mapped["MenuItem"] = relationship()
    ticket: Mapped["Ticket | None"] = relationship(back_populates="items")
