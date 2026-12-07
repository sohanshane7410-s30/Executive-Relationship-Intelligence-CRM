
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent / "crm.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def get_connection():
    """Create a connection to the CRM database."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Initialize all CRM database tables."""

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError("schema.sql was not found")

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = file.read()

    connection = get_connection()

    try:
        connection.executescript(schema)
        connection.commit()
        print("CRM database initialized successfully!")

    except sqlite3.Error as error:
        print(f"Database initialization failed: {error}")
        raise

    finally:
        connection.close()


def test_connection():
    """Verify that the database is working."""

    connection = get_connection()

    try:
        result = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()

        print("Connected to CRM database.")
        print("Available tables:")

        for table in result:
            print("-", table["name"])

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    test_connection()

