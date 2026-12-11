"""Load the starting data: 10 dining tables, 30 menu items, 3 employees.

Run from backend/ after `alembic upgrade head`:
    python seed.py

Safe to run more than once: rows that already exist (matched by table number,
menu item name or employee name) are skipped, never duplicated or changed.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import hash_pin
from app.db import SessionLocal
from app.models import DiningTable, Employee, MenuItem
from app.models.enums import Category, Department, Role, TableShape

# (number, seats, pos_x %, pos_y %). Positions are the table's centre on the
# floor map, as a percentage of the map's width and height.
TABLES: list[tuple[int, int, int, int]] = [
    (1, 2, 15, 20),
    (2, 2, 35, 20),
    (3, 2, 55, 20),
    (4, 2, 75, 20),
    (5, 4, 15, 50),
    (6, 4, 35, 50),
    (7, 4, 55, 50),
    (8, 4, 75, 50),
    (9, 6, 30, 80),
    (10, 6, 60, 80),
]

# (name, price_cents). Money is always whole cents: 1899 = $18.99.
KITCHEN_ITEMS: list[tuple[str, int]] = [
    ("Classic Burger", 1899),
    ("Margherita Pizza", 1699),
    ("Caesar Salad", 1399),
    ("Fish and Chips", 2199),
    ("Chicken Wings", 1599),
    ("Steak Frites", 3299),
    ("Pasta Primavera", 1799),
    ("Club Sandwich", 1599),
    ("Butter Chicken", 1999),
    ("Poutine", 1199),
]

DESSERT_ITEMS: list[tuple[str, int]] = [
    ("Chocolate Lava Cake", 999),
    ("New York Cheesecake", 899),
    ("Apple Crumble", 849),
    ("Creme Brulee", 899),
    ("Tiramisu", 949),
    ("Butter Tart", 499),
    ("Ice Cream Sundae", 799),
    ("Lemon Tart", 849),
    ("Brownie a la Mode", 899),
    ("Nanaimo Bar", 549),
]

# Drinks are made at the Dessert station, so their department is DESSERT.
DRINK_ITEMS: list[tuple[str, int]] = [
    ("Drip Coffee", 299),
    ("Espresso", 349),
    ("Cappuccino", 499),
    ("Latte", 549),
    ("Iced Coffee", 449),
    ("Orange Juice", 449),
    ("Apple Juice", 399),
    ("Cranberry Juice", 399),
    ("Grapefruit Juice", 449),
    ("Pineapple Juice", 449),
]

# Test PINs for the demo only, not real secrets. They must all be different,
# because login finds the employee by PIN alone (Phase 4).
EMPLOYEES: list[tuple[str, Role, str]] = [
    ("Alex Server", Role.SERVER, "1111"),
    ("Jordan Server", Role.SERVER, "2222"),
    ("Sam Manager", Role.MANAGER, "9999"),
]


def seed_tables(db: Session) -> int:
    existing = set(db.scalars(select(DiningTable.number)))
    added = 0
    for number, seats, pos_x, pos_y in TABLES:
        if number in existing:
            continue
        shape = TableShape.ROUND if seats == 6 else TableShape.SQUARE
        db.add(DiningTable(number=number, seats=seats, shape=shape, pos_x=pos_x, pos_y=pos_y))
        added += 1
    return added


def seed_menu(db: Session) -> int:
    existing = set(db.scalars(select(MenuItem.name)))
    groups = [
        (KITCHEN_ITEMS, Department.KITCHEN, Category.FOOD),
        (DESSERT_ITEMS, Department.DESSERT, Category.DESSERT),
        (DRINK_ITEMS, Department.DESSERT, Category.DRINK),
    ]
    added = 0
    for items, department, category in groups:
        for name, price_cents in items:
            if name in existing:
                continue
            db.add(
                MenuItem(
                    name=name, price_cents=price_cents, department=department, category=category
                )
            )
            added += 1
    return added


def seed_employees(db: Session) -> int:
    existing = set(db.scalars(select(Employee.name)))
    added = 0
    for name, role, pin in EMPLOYEES:
        if name in existing:
            continue
        db.add(Employee(name=name, role=role, pin_hash=hash_pin(pin)))
        added += 1
    return added


def main() -> None:
    # One transaction: either everything below is saved, or nothing is.
    with SessionLocal.begin() as db:
        tables = seed_tables(db)
        menu = seed_menu(db)
        employees = seed_employees(db)
    print(f"Added {tables} tables, {menu} menu items, {employees} employees.")


if __name__ == "__main__":
    main()
