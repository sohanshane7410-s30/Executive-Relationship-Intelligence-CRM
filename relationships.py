
from database import get_connection


def calculate_relationship_score(
    interaction_count,
    days_since_last_contact,
    meaningful_interactions
):
    """
    Calculate relationship strength from 0 to 100.
    This is a heuristic, not a validated prediction.
    """

    interaction_score = min(interaction_count * 5, 30)

    if days_since_last_contact is None:
        recency_score = 0
    elif days_since_last_contact <= 30:
        recency_score = 30
    elif days_since_last_contact <= 90:
        recency_score = 20
    elif days_since_last_contact <= 180:
        recency_score = 10
    else:
        recency_score = 0

    meaningful_score = min(meaningful_interactions * 10, 40)

    return min(
        interaction_score + recency_score + meaningful_score,
        100
    )


def get_relationship_status(score):
    """Convert a numeric score into a relationship category."""

    if score >= 80:
        return "Strong"
    elif score >= 60:
        return "Established"
    elif score >= 30:
        return "Developing"
    return "New"


def update_relationship(executive_id, score, last_contact_date=None):
    """Save relationship intelligence for an executive."""

    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100.")

    connection = get_connection()

    try:
        status = get_relationship_status(score)

        connection.execute("""
            INSERT INTO relationships (
                executive_id,
                relationship_strength,
                relationship_status,
                last_contact_date
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(executive_id)
            DO UPDATE SET
                relationship_strength = excluded.relationship_strength,
                relationship_status = excluded.relationship_status,
                last_contact_date = excluded.last_contact_date
        """, (
            executive_id,
            score,
            status,
            last_contact_date
        ))

        connection.commit()

    finally:
        connection.close()


def get_all_relationships():
    """Retrieve relationship intelligence for all executives."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                r.*,
                e.full_name,
                e.current_title
            FROM relationships r
            JOIN executives e
                ON r.executive_id = e.executive_id
            ORDER BY r.relationship_strength DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()

