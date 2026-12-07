
from database import get_connection


def add_executive(
    full_name,
    current_title,
    organization_id=None,
    location=None,
    years_experience=None,
    professional_summary=None,
    linkedin_url=None
):
    """Register a new executive."""

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO executives (
                full_name,
                current_title,
                organization_id,
                location,
                years_experience,
                professional_summary,
                linkedin_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            full_name,
            current_title,
            organization_id,
            location,
            years_experience,
            professional_summary,
            linkedin_url
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_all_executives():
    """Retrieve all executive profiles."""

    connection = get_connection()

    try:
        executives = connection.execute("""
            SELECT
                e.*,
                o.organization_name
            FROM executives e
            LEFT JOIN organizations o
                ON e.organization_id = o.organization_id
            ORDER BY e.full_name
        """).fetchall()

        return [dict(row) for row in executives]

    finally:
        connection.close()


def search_executives(keyword):
    """Search executives by name, title, or organization."""

    connection = get_connection()

    try:
        search_term = f"%{keyword}%"

        results = connection.execute("""
            SELECT
                e.*,
                o.organization_name
            FROM executives e
            LEFT JOIN organizations o
                ON e.organization_id = o.organization_id
            WHERE e.full_name LIKE ?
               OR e.current_title LIKE ?
               OR o.organization_name LIKE ?
            ORDER BY e.full_name
        """, (search_term, search_term, search_term)).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()

