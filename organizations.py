
from database import get_connection


def add_organization(
    organization_name,
    industry=None,
    headquarters=None,
    website=None
):
    """Register a new organization."""

    if not organization_name or not organization_name.strip():
        raise ValueError("Organization name is required.")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO organizations (
                organization_name,
                industry,
                headquarters,
                website
            )
            VALUES (?, ?, ?, ?)
        """, (
            organization_name.strip(),
            industry,
            headquarters,
            website
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_all_organizations():
    """Retrieve all organizations."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT *
            FROM organizations
            ORDER BY organization_name
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def search_organizations(keyword):
    """Search organizations by name or industry."""

    connection = get_connection()

    try:
        search_term = f"%{keyword}%"

        results = connection.execute("""
            SELECT *
            FROM organizations
            WHERE organization_name LIKE ?
               OR industry LIKE ?
            ORDER BY organization_name
        """, (search_term, search_term)).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()

