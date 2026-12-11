"""Fixed choice lists used by the models.

StrEnum members are also plain strings, so Role.SERVER == "SERVER".
"""

from enum import StrEnum


class Role(StrEnum):
    SERVER = "SERVER"
    MANAGER = "MANAGER"


class TableShape(StrEnum):
    SQUARE = "SQUARE"
    ROUND = "ROUND"


class Department(StrEnum):
    """Which station screen an item is sent to."""

    KITCHEN = "KITCHEN"
    DESSERT = "DESSERT"


class Category(StrEnum):
    """Which menu tab an item appears under."""

    FOOD = "FOOD"
    DESSERT = "DESSERT"
    DRINK = "DRINK"


class CheckStatus(StrEnum):
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class TicketStatus(StrEnum):
    NEW = "NEW"
    READY = "READY"


class PaymentMethod(StrEnum):
    CASH = "CASH"
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"
    GIFT_CARD = "GIFT_CARD"
