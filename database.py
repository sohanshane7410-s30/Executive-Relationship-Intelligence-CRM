
import os
import re
import sqlite3
from pathlib import Path


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DATABASE_PATH = Path(__file__).parent / "crm.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"

_DEFAULT_DATABASE_PATH = DATABASE_PATH

REQUIRED_TABLES = {
    "organizations",
    "executives",
    "interactions",
    "relationships",
    "opportunities",
    "executive_opportunities",
}

PRIMARY_KEYS = {
    "organizations": "organization_id",
    "executives": "executive_id",
    "interactions": "interaction_id",
    "relationships": "relationship_id",
    "opportunities": "opportunity_id",
}


# ============================================================
# NEON CONNECTION SETTINGS
# ============================================================

def get_database_url():
    """
    Read the Neon PostgreSQL connection string.

    Priority:
    1. Environment variable
    2. Streamlit Cloud Secrets

    SQLite is reserved for isolated tests that override
    DATABASE_PATH. The deployed application requires Neon.
    """

    # Isolated SQLite database used by tests.
    if DATABASE_PATH != _DEFAULT_DATABASE_PATH:
        return None

    database_url = os.getenv("NEON_DATABASE_URL")

    if database_url:
        return database_url.strip()

    try:
        import streamlit as st

        database_url = st.secrets.get("NEON_DATABASE_URL")

        if database_url:
            return str(database_url).strip()

    except Exception:
        pass

    return None


# ============================================================
# POSTGRESQL ROW COMPATIBILITY
# ============================================================

class HybridRow(dict):
    """
    Supports both dictionary and positional row access:

        row["column_name"]
        row[0]
    """

    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]

        return super().__getitem__(key)


def convert_row(row):
    if row is None:
        return None

    if isinstance(row, dict):
        return HybridRow(row)

    return row


# ============================================================
# POSTGRESQL CURSOR COMPATIBILITY
# ============================================================

_PENDING_NOT_FETCHED = object()


class PostgresCursorAdapter:

    def __init__(self, cursor, lastrowid_column=None):
        self.cursor = cursor
        self.lastrowid_column = lastrowid_column
        self.pending_row = _PENDING_NOT_FETCHED

    @property
    def lastrowid(self):

        if not self.lastrowid_column:
            return None

        if self.pending_row is _PENDING_NOT_FETCHED:
            self.pending_row = convert_row(self.cursor.fetchone())

        if self.pending_row is None:
            return None

        return self.pending_row.get(self.lastrowid_column)

    @property
    def rowcount(self):
        return self.cursor.rowcount

    def fetchone(self):

        if self.pending_row is not _PENDING_NOT_FETCHED:
            row = self.pending_row
            self.pending_row = _PENDING_NOT_FETCHED
            return row

        return convert_row(self.cursor.fetchone())

    def fetchall(self):

        rows = []

        if self.pending_row is not _PENDING_NOT_FETCHED:

            if self.pending_row is not None:
                rows.append(self.pending_row)

            self.pending_row = _PENDING_NOT_FETCHED

        rows.extend(
            convert_row(row)
            for row in self.cursor.fetchall()
        )

        return rows

    def __getattr__(self, name):
        return getattr(self.cursor, name)


# ============================================================
# SQLITE TO POSTGRESQL SQL COMPATIBILITY
# ============================================================

def adapt_sql_for_postgres(sql):
    """
    Adapt SQLite expressions used by the CRM
    to PostgreSQL-compatible SQL.
    """

    # PostgreSQL uses BEGIN instead of BEGIN IMMEDIATE.
    sql = re.sub(
        r"^\s*BEGIN\s+IMMEDIATE\s*;?\s*$",
        "BEGIN",
        sql,
        flags=re.IGNORECASE
    )

    # julianday('now') - julianday(?)
    sql = re.sub(
        r"julianday\s*\(\s*'now'\s*\)"
        r"\s*-\s*julianday\s*\(\s*\?\s*\)",
        "CURRENT_DATE - CAST(? AS DATE)",
        sql,
        flags=re.IGNORECASE
    )

    # DATE('now') -> CURRENT_DATE
    sql = re.sub(
        r"DATE\s*\(\s*'now'\s*\)",
        "CURRENT_DATE",
        sql,
        flags=re.IGNORECASE
    )

    # DATE(column) -> CAST(column AS DATE)
    sql = re.sub(
        r"\bDATE\s*\(\s*([a-zA-Z_][a-zA-Z0-9_.]*)\s*\)",
        r"CAST(\1 AS DATE)",
        sql,
        flags=re.IGNORECASE
    )

    # strftime('%Y-%m', column) -> TO_CHAR(column, 'YYYY-MM')
    sql = re.sub(
        r"strftime\s*\(\s*'%Y-%m'\s*,\s*([^)]+)\)",
        r"TO_CHAR(\1, 'YYYY-MM')",
        sql,
        flags=re.IGNORECASE
    )

    # Convert SQLite placeholders to psycopg placeholders.
    sql = sql.replace("?", "%s")

    return sql


# ============================================================
# AUTOMATIC PRIMARY KEY RETURNING
# ============================================================

def add_returning_clause(sql):
    """
    PostgreSQL uses RETURNING instead of SQLite lastrowid.
    Add RETURNING for supported single-primary-key inserts.
    """

    if re.search(r"\bRETURNING\b", sql, flags=re.IGNORECASE):
        return sql, None

    match = re.match(
        r"\s*INSERT\s+INTO\s+(?:public\.)?"
        r"([a-zA-Z_][a-zA-Z0-9_]*)\b",
        sql,
        flags=re.IGNORECASE
    )

    if not match:
        return sql, None

    table_name = match.group(1).lower()

    primary_key = PRIMARY_KEYS.get(table_name)

    if not primary_key:
        return sql, None

    sql = sql.rstrip().rstrip(";")
    sql += f" RETURNING {primary_key}"

    return sql, primary_key


# ============================================================
# POSTGRESQL CONNECTION ADAPTER
# ============================================================

class PostgresConnectionAdapter:
    """
    Provides the SQLite-like execute interface
    expected by the existing CRM application.
    """

    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=None):

        sql = adapt_sql_for_postgres(sql)

        sql, primary_key = add_returning_clause(sql)

        if params is None:
            cursor = self.connection.execute(sql)
        else:
            cursor = self.connection.execute(sql, params)

        return PostgresCursorAdapter(
            cursor,
            lastrowid_column=primary_key
        )

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():
    """
    Connect to Neon PostgreSQL.

    SQLite is allowed only when DATABASE_PATH has been
    explicitly overridden for isolated tests.

    No silent empty SQLite fallback is allowed in production.
    """

    database_url = get_database_url()

    if database_url:

        try:
            import psycopg
            from psycopg.conninfo import make_conninfo
            from psycopg.rows import dict_row

        except ImportError as error:
            raise RuntimeError(
                "The PostgreSQL driver is missing. "
                "Add psycopg[binary] to requirements.txt."
            ) from error

        try:

            connection_string = make_conninfo(
                database_url,
                sslmode="require"
            )

            postgres_connection = psycopg.connect(
                connection_string,
                row_factory=dict_row,
                connect_timeout=15
            )

            return PostgresConnectionAdapter(
                postgres_connection
            )

        except Exception as error:
            raise RuntimeError(
                "Could not connect to Neon PostgreSQL. "
                "Verify NEON_DATABASE_URL in Streamlit Cloud Secrets "
                "and check your Neon project connection settings. "
                f"Details: {error}"
            ) from error

    # SQLite is limited to explicitly isolated test databases.
    if DATABASE_PATH != _DEFAULT_DATABASE_PATH:

        connection = sqlite3.connect(DATABASE_PATH)

        connection.execute("PRAGMA foreign_keys = ON")
        connection.row_factory = sqlite3.Row

        return connection

    raise RuntimeError(
        "NEON_DATABASE_URL is missing. "
        "Configure it in Streamlit Cloud Settings → Secrets. "
        "The application will not silently create an empty SQLite database."
    )


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def initialize_database():
    """
    Verify that all six Neon CRM tables exist.

    Neon tables are created using the Neon SQL Editor.
    This function never overwrites existing database records.
    """

    database_url = get_database_url()

    if database_url:

        connection = get_connection()

        try:

            rows = connection.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """).fetchall()

            existing_tables = {
                row["table_name"] for row in rows
            }

            missing_tables = REQUIRED_TABLES - existing_tables

            if missing_tables:
                raise RuntimeError(
                    "Neon database is missing these CRM tables: "
                    + ", ".join(sorted(missing_tables))
                )

            print(
                "Neon PostgreSQL verified. "
                "All six CRM tables exist."
            )

        finally:
            connection.close()

        return

    # SQLite initialization for isolated tests.
    if DATABASE_PATH != _DEFAULT_DATABASE_PATH:

        if not SCHEMA_PATH.exists():
            raise FileNotFoundError("schema.sql was not found.")

        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            schema = file.read()

        connection = get_connection()

        try:
            connection.executescript(schema)
            connection.commit()

        finally:
            connection.close()

        return

    raise RuntimeError(
        "NEON_DATABASE_URL is missing. "
        "Configure your Neon connection in Streamlit Cloud Secrets."
    )


# ============================================================
# DATABASE CONNECTION TEST
# ============================================================

def test_connection():

    connection = get_connection()

    try:

        if isinstance(connection, PostgresConnectionAdapter):

            result = connection.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name
            """).fetchall()

            print("Connected to Neon PostgreSQL.")

        else:

            result = connection.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                ORDER BY name
            """).fetchall()

            print("Connected to isolated SQLite test database.")

        print("Available tables:")

        for table in result:
            print("-", list(table.values())[0] if isinstance(table, dict) else table["name"])

    finally:
        connection.close()


# ============================================================
# DIRECT EXECUTION
# ============================================================

if __name__ == "__main__":

    initialize_database()
    test_connection()
