"""All models in one place.

Importing this package registers every table on Base.metadata, which is what
Alembic compares against the database to write migrations.
"""

from app.models.base import Base
from app.models.check import Check
from app.models.check_item import CheckItem
from app.models.dining_table import DiningTable
from app.models.employee import Employee
from app.models.event import Event
from app.models.menu_item import MenuItem
from app.models.payment import Payment
from app.models.ticket import Ticket

__all__ = [
    "Base",
    "Check",
    "CheckItem",
    "DiningTable",
    "Employee",
    "Event",
    "MenuItem",
    "Payment",
    "Ticket",
]
