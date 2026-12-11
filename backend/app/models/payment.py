from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, enum_column
from app.models.enums import PaymentMethod

if TYPE_CHECKING:
    from app.models.check import Check
    from app.models.employee import Employee


class Payment(Base):
    """Money received against a check."""

    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("amount_cents >= 0", name="amount_not_negative"),
        CheckConstraint("tip_cents >= 0", name="tip_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    check_id: Mapped[int] = mapped_column(ForeignKey("checks.id"), index=True)
    method: Mapped[PaymentMethod] = mapped_column(enum_column(PaymentMethod, "method"))
    amount_cents: Mapped[int]
    tip_cents: Mapped[int] = mapped_column(default=0, server_default="0")
    created_by: Mapped[int] = mapped_column(ForeignKey("employees.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    check: Mapped["Check"] = relationship(back_populates="payments")
    employee: Mapped["Employee"] = relationship()
