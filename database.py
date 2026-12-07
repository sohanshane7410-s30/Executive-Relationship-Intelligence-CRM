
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
# SECRET MANAGEMENT
# ============================================================

def get_database_url():
    """
    Read the Supabase PostgreSQL connection string.

    Priority:
    1. Environment variable
    2. Streamlit Community Cloud secrets

    When tests override DATABASE_PATH, SQLite is used.
    """

    # Preserve isolated SQLite databases used by unit tests.
    if DATABASE_PATH != _DEFAULT_DATABASE_PATH:
        return None

    database_url = os.getenv("SUPABASE_DB_URL")

    if database_url:
        return database_url.strip()

    try:
        import streamlit as st

        database_url = st.secrets.get("SUPABASE_DB_URL")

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
    Dictionary row that supports both:

        row["column_name"]
        row[0]

    This preserves compatibility with existing CRM modules.
    """

    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]

        return super().__getitem__(key)


def convert_row(row):
    """Convert PostgreSQL dictionary rows into HybridRow objects."""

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
    """
    Compatibility adapter for psycopg cursors.

    Supports:
    - fetchone()
    - fetchall()
    - rowcount
    - lastrowid
    """

    def __init__(self, cursor, lastrowid_column=None):
        self.cursor = cursor
        self.lastrowid_column = lastrowid_column
        self.pending_row = _PENDING_NOT_FETCHED

    @property
    def lastrowid(self):
        """
        PostgreSQL uses RETURNING instead of SQLite lastrowid.
        The connection adapter adds RETURNING to supported inserts.
        """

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
# SQL COMPATIBILITY
# ============================================================

def adapt_sql_for_postgres(sql):
    """
    Translate SQLite syntax currently used by the CRM
    into equivalent PostgreSQL expressions.
    """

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

    # strftime('%Y-%m', column) -> TO_CHAR(column, 'YYYY-MM')
    sql = re.sub(
        r"strftime\s*\(\s*'%Y-%m'\s*,\s*([^)]+)\)",
        r"TO_CHAR(\1, 'YYYY-MM')",
        sql,
        flags=re.IGNORECASE
    )

    # Convert SQLite parameter placeholders to psycopg placeholders.
    sql = sql.replace("?", "%s")

    return sql


def add_returning_clause(sql):
    """
    Add RETURNING for tables with a single primary key.

    This reproduces the lastrowid behavior used by the CRM modules.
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
    Provides a SQLite-like interface over psycopg 3.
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
    Connect to Supabase PostgreSQL when configured.

    Use local SQLite otherwise, including during unit tests.
    """

    database_url = get_database_url()

    if database_url:

        try:
            import psycopg
            from psycopg.conninfo import make_conninfo
            from psycopg.rows import dict_row

        except ImportError as error:
            raise RuntimeError(
                "Psycopg is missing. Add psycopg[binary] "
                "to requirements.txt."
            ) from error

        try:
            connection_string = make_conninfo(
                database_url,
                sslmode="require"
            )

            postgres_connection = psycopg.connect(
                connection_string,
                row_factory=dict_row
            )

            return PostgresConnectionAdapter(
                postgres_connection
            )

        except Exception as error:
            raise RuntimeError(
                "Could not connect to Supabase PostgreSQL. "
                "Check SUPABASE_DB_URL, the database password, "
                "and the Session Pooler connection details."
            ) from error

    # Local SQLite connection.
    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("PRAGMA foreign_keys = ON")
    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# INITIALIZE DATABASE
# ============================================================

def initialize_database():
    """
    Initialize local SQLite or verify existing Supabase tables.

    Supabase tables are created through the Supabase SQL Editor,
    so this function does not execute the SQLite schema on PostgreSQL.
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
                    "Supabase database is missing these tables: "
                    + ", ".join(sorted(missing_tables))
                )

            print(
                "Supabase PostgreSQL connection verified. "
                "All six CRM tables exist."
            )

        finally:
            connection.close()

        return

    # Local SQLite initialization.
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            "schema.sql was not found."
        )

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = file.read()

    connection = get_connection()

    try:
        connection.executescript(schema)
        connection.commit()

        print("Local SQLite CRM database initialized successfully.")

    except sqlite3.Error as error:
        print(f"Database initialization failed: {error}")
        raise

    finally:
        connection.close()


# ============================================================
# TEST DATABASE CONNECTION
# ============================================================

def test_connection():
    """Verify the active database connection and list its tables."""

    database_url = get_database_url()

    connection = get_connection()

    try:

        if database_url:
            result = connection.execute("""
                SELECT table_name AS name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name
            """).fetchall()

            print("Connected to Supabase PostgreSQL.")

        else:
            result = connection.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                ORDER BY name
            """).fetchall()

            print("Connected to local SQLite database.")

        print("Available tables:")

        for table in result:
            print("-", table["name"])

    finally:
        connection.close()


# ============================================================
# DIRECT EXECUTION
# ============================================================

if __name__ == "__main__":
    initialize_database()
    test_connection()
