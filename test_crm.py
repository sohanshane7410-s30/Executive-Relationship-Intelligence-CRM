
import unittest
import tempfile
import os

import database
import relationships


class TestCRM(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.original_db = database.DATABASE_PATH
        self.original_schema = database.SCHEMA_PATH

        database.DATABASE_PATH = (
            os.path.join(self.temp_dir.name, "test_crm.db")
        )

        database.SCHEMA_PATH = (
            self.original_schema
        )

        database.initialize_database()

    def tearDown(self):
        database.DATABASE_PATH = self.original_db
        database.SCHEMA_PATH = self.original_schema

        self.temp_dir.cleanup()

    def test_database_connection(self):
        connection = database.get_connection()

        result = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

        table_names = [row["name"] for row in result]

        self.assertIn("executives", table_names)
        self.assertIn("organizations", table_names)
        self.assertIn("interactions", table_names)
        self.assertIn("relationships", table_names)
        self.assertIn("opportunities", table_names)

        connection.close()

    def test_relationship_scoring(self):

        score = relationships.calculate_relationship_score(
            interaction_count=4,
            days_since_last_contact=15,
            meaningful_interactions=3
        )

        self.assertEqual(score, 100)

    def test_relationship_status(self):

        self.assertEqual(
            relationships.get_relationship_status(90),
            "Strong"
        )

        self.assertEqual(
            relationships.get_relationship_status(65),
            "Established"
        )

        self.assertEqual(
            relationships.get_relationship_status(40),
            "Developing"
        )

        self.assertEqual(
            relationships.get_relationship_status(10),
            "New"
        )

    def test_invalid_relationship_score(self):

        with self.assertRaises(ValueError):
            relationships.update_relationship(1, 150)


if __name__ == "__main__":
    unittest.main()

