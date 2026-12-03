from pathlib import Path

from database import (
    cache_info,
    get_products_cached,
    init_database,
    join_products_with_categories,
    seed_database,
    update_product_price,
)
from orm_models import one_table_demo, relationship_demo


def main() -> None:
    sqlite_db = Path(__file__).with_name("lab7.db")
    orm_db = Path(__file__).with_name("lab7_orm.db")

    init_database(sqlite_db)
    seed_database(sqlite_db)

    print("Лабораторная работа №7, вариант 8")

    print("\nСреднее №8 — JOIN:")
    for row in join_products_with_categories(sqlite_db):
        print(row)

    print("\nСреднее №4 — обновление записи:")
    update_product_price(sqlite_db, product_id=1, new_price=1150.0)
    for row in join_products_with_categories(sqlite_db):
        if row["id"] == 1:
            print(row)

    print("\nПовышенное №8 — кэширование запросов:")
    get_products_cached(sqlite_db)
    print("После первого запроса:", cache_info())
    get_products_cached(sqlite_db)
    print("После второго запроса:", cache_info())

    print("\nСреднее №10 — SQLAlchemy для одной таблицы:")
    for user in one_table_demo(orm_db):
        print(user)

    print("\nПовышенное №1 — SQLAlchemy, несколько таблиц и связь:")
    for author, book in relationship_demo(orm_db):
        print(f"{author}: {book}")


if __name__ == "__main__":
    main()
