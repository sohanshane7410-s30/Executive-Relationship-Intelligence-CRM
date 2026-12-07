
from database import get_connection


VALID_INTERACTION_TYPES = [
    "Email",
    "Phone Call",
    "Video Meeting",
    "In-Person Meeting",
    "LinkedIn Message",
    "Other"
]


def add_interaction(
    executive_id,
    interaction_type,
    notes,
    interaction_date=None,
    next_followup_date=None
):
    """Record a professional interaction."""

    if interaction_type not in VALID_INTERACTION_TYPES:
        raise ValueError("Invalid interaction type.")

    if not notes or not notes.strip():
        raise ValueError("Interaction notes are required.")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO interactions (
                executive_id,
                interaction_type,
                interaction_date,
                notes,
                next_followup_date
            )
            VALUES (?, ?, COALESCE(?, CURRENT_TIMESTAMP), ?, ?)
        """, (
            executive_id,
            interaction_type,
            interaction_date,
            notes.strip(),
            next_followup_date
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_executive_interactions(executive_id):
    """Retrieve interaction history for one executive."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT *
            FROM interactions
            WHERE executive_id = ?
            ORDER BY interaction_date DESC
        """, (executive_id,)).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def get_upcoming_followups():
    """Find interactions with follow-ups due today or later."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                i.*,
                e.full_name,
                e.current_title
            FROM interactions i
            JOIN executives e
                ON i.executive_id = e.executive_id
            WHERE i.next_followup_date >= DATE('now')
            ORDER BY i.next_followup_date ASC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def get_interaction_count():
    """Calculate total recorded interactions."""

    connection = get_connection()

    try:
        result = connection.execute("""
            SELECT COUNT(*) AS total
            FROM interactions
        """).fetchone()

        return result["total"]

    finally:
        connection.close()

