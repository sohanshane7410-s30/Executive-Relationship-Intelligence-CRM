
import tempfile
import unittest
from pathlib import Path

import database
import relationships


class TestCRM(unittest.TestCase):

    def setUp(self):
        # Create an isolated temporary database for each test.
        self.temp_directory = tempfile.TemporaryDirectory()

        self.original_database_path = database.DATABASE_PATH

        database.DATABASE_PATH = (
            Path(self.temp_directory.name) / "test_crm.db"
        )

        # Initialize the temporary database using the real schema.
        database.initialize_database()

    def tearDown(self):
        # Restore the original database configuration.
        database.DATABASE_PATH = self.original_database_path

        self.temp_directory.cleanup()

    def test_database_connection(self):
        connection = database.get_connection()

        try:
            tables = connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            ).fetchall()

            table_names = {row["name"] for row in tables}

            expected_tables = {
                "organizations",
                "executives",
                "interactions",
                "relationships",
                "opportunities",
                "executive_opportunities"
            }

            self.assertTrue(
                expected_tables.issubset(table_names)
            )

        finally:
            connection.close()

    def test_relationship_scoring(self):
        score = relationships.calculate_relationship_score(
            interaction_count=4,
            days_since_last_contact=15,
            meaningful_interactions=3
        )

        # 20 interaction points + 30 recency points
        # + 30 meaningful interaction points = 80.
        self.assertEqual(score, 80)

    def test_relationship_status(self):
        self.assertEqual(
            relationships.get_relationship_status(90),
            "Strong"
        )

        self.assertEqual(
            relationships.get_relationship_status(70),
            "Established"
        )

        self.assertEqual(
            relationships.get_relationship_status(40),
            "Developing"
        )

        self.assertEqual(
            relationships.get_relationship_status(20),
            "New"
        )

    def test_invalid_relationship_score(self):
        with self.assertRaises(ValueError):
            relationships.update_relationship(1, 150)


if __name__ == "__main__":
    unittest.main()
