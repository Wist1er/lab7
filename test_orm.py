import tempfile
import unittest
from pathlib import Path

from orm_models import one_table_demo, relationship_demo


class TestSQLAlchemyTasks(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "orm.db"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_one_table(self):
        users = one_table_demo(self.db_path)
        self.assertEqual([user.name for user in users], ["Никита", "Анна"])

    def test_relationship(self):
        rows = relationship_demo(self.db_path)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][0], "Александр Пушкин")
        self.assertEqual(rows[0][1], "Капитанская дочка")


if __name__ == "__main__":
    unittest.main()
