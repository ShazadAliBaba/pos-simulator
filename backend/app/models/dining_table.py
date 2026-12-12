from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, enum_column
from app.models.enums import TableShape

if TYPE_CHECKING:
    from app.models.check import Check


class DiningTable(Base):
    """A table on the floor map. Its status is calculated from its open check, not stored."""

    __tablename__ = "dining_tables"
    __table_args__ = (
        CheckConstraint("number >= 1", name="number_positive"),
        CheckConstraint("seats >= 1", name="seats_positive"),
        # Position on the floor map as a percentage of its width/height.
        CheckConstraint("pos_x BETWEEN 0 AND 100", name="pos_x_percent"),
        CheckConstraint("pos_y BETWEEN 0 AND 100", name="pos_y_percent"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[int] = mapped_column(unique=True)
    seats: Mapped[int]
    shape: Mapped[TableShape] = mapped_column(enum_column(TableShape, "shape"))
    pos_x: Mapped[int]
    pos_y: Mapped[int]

    checks: Mapped[list["Check"]] = relationship(back_populates="table")
