from __future__ import annotations

import sqlite3
from functools import lru_cache
from pathlib import Path


def connect(db_path: str | Path) -> sqlite3.Connection:
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    return connection


def init_database(db_path: str | Path) -> None:
    """Создаёт две связанные таблицы SQLite для демонстрации JOIN."""
    with connect(db_path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                category_id INTEGER NOT NULL,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            );
            """
        )


def seed_database(db_path: str | Path) -> None:
    """Заполняет БД тестовыми данными, если таблицы пусты."""
    with connect(db_path) as connection:
        category_count = connection.execute(
            "SELECT COUNT(*) AS count FROM categories"
        ).fetchone()["count"]

        if category_count == 0:
            connection.executemany(
                "INSERT INTO categories(name) VALUES (?)",
                [("Ноутбуки",), ("Периферия",)],
            )

        product_count = connection.execute(
            "SELECT COUNT(*) AS count FROM products"
        ).fetchone()["count"]

        if product_count == 0:
            connection.executemany(
                """
                INSERT INTO products(name, price, category_id)
                VALUES (?, ?, ?)
                """,
                [
                    ("Ноутбук", 1200.0, 1),
                    ("Мышь", 25.0, 2),
                    ("Клавиатура", 70.0, 2),
                ],
            )

    clear_product_cache()


def update_product_price(
    db_path: str | Path,
    product_id: int,
    new_price: float,
) -> bool:
    """Среднее №4 — обновляет запись в таблице products."""
    with connect(db_path) as connection:
        cursor = connection.execute(
            "UPDATE products SET price = ? WHERE id = ?",
            (new_price, product_id),
        )
        updated = cursor.rowcount > 0

    clear_product_cache()
    return updated


def join_products_with_categories(db_path: str | Path) -> list[dict]:
    """Среднее №8 — выполняет JOIN двух таблиц."""
    with connect(db_path) as connection:
        rows = connection.execute(
            """
            SELECT
                products.id,
                products.name AS product,
                products.price,
                categories.name AS category
            FROM products
            JOIN categories
                ON products.category_id = categories.id
            ORDER BY products.id
            """
        ).fetchall()

    return [dict(row) for row in rows]


@lru_cache(maxsize=32)
def _cached_products(db_path: str) -> tuple[tuple, ...]:
    """Внутренняя кэшируемая функция чтения."""
    with connect(db_path) as connection:
        rows = connection.execute(
            "SELECT id, name, price, category_id FROM products ORDER BY id"
        ).fetchall()

    return tuple(
        (row["id"], row["name"], row["price"], row["category_id"])
        for row in rows
    )


def get_products_cached(db_path: str | Path) -> list[dict]:
    """Повышенное №8 — возвращает данные с кэшированием запроса."""
    cached = _cached_products(str(Path(db_path)))
    return [
        {
            "id": row[0],
            "name": row[1],
            "price": row[2],
            "category_id": row[3],
        }
        for row in cached
    ]


def clear_product_cache() -> None:
    _cached_products.cache_clear()


def cache_info():
    """Возвращает статистику lru_cache для демонстрации."""
    return _cached_products.cache_info()
