
from database import get_connection


VALID_OPPORTUNITY_STATUSES = [
    "Open",
    "On Hold",
    "Closed"
]


def add_opportunity(
    role_title,
    organization_id=None,
    industry=None,
    seniority_level=None,
    role_description=None
):
    """Create a new executive search opportunity."""

    if not role_title or not role_title.strip():
        raise ValueError("Role title is required.")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO opportunities (
                role_title,
                organization_id,
                industry,
                seniority_level,
                role_description
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            role_title.strip(),
            organization_id,
            industry,
            seniority_level,
            role_description
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_all_opportunities():
    """Retrieve all leadership opportunities."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                op.*,
                org.organization_name
            FROM opportunities op
            LEFT JOIN organizations org
                ON op.organization_id = org.organization_id
            ORDER BY op.created_at DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def update_opportunity_status(opportunity_id, status):
    """Update an opportunity's status."""

    if status not in VALID_OPPORTUNITY_STATUSES:
        raise ValueError("Invalid opportunity status.")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            UPDATE opportunities
            SET status = ?
            WHERE opportunity_id = ?
        """, (status, opportunity_id))

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


def match_executive_to_opportunity(
    executive_id,
    opportunity_id,
    match_score
):
    """Save an executive-opportunity match."""

    if not 0 <= match_score <= 100:
        raise ValueError("Match score must be between 0 and 100.")

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO executive_opportunities (
                executive_id,
                opportunity_id,
                match_score,
                match_status
            )
            VALUES (?, ?, ?, 'Under Review')

            ON CONFLICT(executive_id, opportunity_id)
            DO UPDATE SET
                match_score = excluded.match_score
        """, (
            executive_id,
            opportunity_id,
            match_score
        ))

        connection.commit()

    finally:
        connection.close()


def get_opportunity_candidates(opportunity_id):
    """Retrieve executives matched to an opportunity."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                e.executive_id,
                e.full_name,
                e.current_title,
                e.location,
                eo.match_score,
                eo.match_status
            FROM executive_opportunities eo
            JOIN executives e
                ON eo.executive_id = e.executive_id
            WHERE eo.opportunity_id = ?
            ORDER BY eo.match_score DESC
        """, (opportunity_id,)).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()

