from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, enum_column
from app.models.enums import Category, Department


class MenuItem(Base):
    """Something on the menu.

    department decides which station screen it goes to; category decides its
    menu tab. Drinks are category DRINK with department DESSERT.
    """

    __tablename__ = "menu_items"
    __table_args__ = (CheckConstraint("price_cents >= 0", name="price_not_negative"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)
    price_cents: Mapped[int]
    department: Mapped[Department] = mapped_column(enum_column(Department, "department"))
    category: Mapped[Category] = mapped_column(enum_column(Category, "category"))
    active: Mapped[bool] = mapped_column(default=True, server_default="true")
