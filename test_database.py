import tempfile
import unittest
from pathlib import Path

from database import (
    cache_info,
    get_products_cached,
    init_database,
    join_products_with_categories,
    seed_database,
    update_product_price,
)


class TestSQLiteTasks(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        init_database(self.db_path)
        seed_database(self.db_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_join(self):
        rows = join_products_with_categories(self.db_path)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["category"], "Ноутбуки")
        self.assertEqual(rows[1]["category"], "Периферия")

    def test_update_record(self):
        self.assertTrue(update_product_price(self.db_path, 1, 999.0))
        rows = join_products_with_categories(self.db_path)
        first = next(row for row in rows if row["id"] == 1)
        self.assertEqual(first["price"], 999.0)

    def test_query_cache(self):
        get_products_cached(self.db_path)
        first_info = cache_info()

        get_products_cached(self.db_path)
        second_info = cache_info()

        self.assertEqual(second_info.hits, first_info.hits + 1)


if __name__ == "__main__":
    unittest.main()
