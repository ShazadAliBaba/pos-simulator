"""The shared Base class every model inherits from."""

from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import DateTime, Enum, MetaData
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase

# Predictable names for keys, indexes and constraints, e.g.
# "fk_checks_table_id_dining_tables". Alembic needs stable names to
# alter or drop a constraint in a later migration.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)

    # Default column types for Python type hints used in the models.
    type_annotation_map = {
        datetime: DateTime(timezone=True),  # timestamptz: always stores the time zone
        dict[str, Any]: JSONB,
    }


def enum_column(enum_cls: type[StrEnum], name: str) -> Enum:
    """Store a choice list as VARCHAR plus a CHECK constraint, not a Postgres ENUM.

    Adding a new choice later is a one-line migration that swaps the
    CHECK constraint, instead of ALTER TYPE on a Postgres ENUM.
    """
    return Enum(
        enum_cls,
        name=name,
        native_enum=False,
        create_constraint=True,
        # Save the value ("KITCHEN"), not the Python member name.
        values_callable=lambda e: [m.value for m in e],
        length=20,
    )
