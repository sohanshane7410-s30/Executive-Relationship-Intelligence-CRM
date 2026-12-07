
from database import get_connection


def get_crm_overview():
    """Return the main CRM business metrics."""

    connection = get_connection()

    try:
        queries = {
            "total_executives":
                "SELECT COUNT(*) FROM executives",

            "total_organizations":
                "SELECT COUNT(*) FROM organizations",

            "total_interactions":
                "SELECT COUNT(*) FROM interactions",

            "total_opportunities":
                "SELECT COUNT(*) FROM opportunities",

            "open_opportunities":
                "SELECT COUNT(*) FROM opportunities WHERE status = 'Open'",

            "total_relationships":
                "SELECT COUNT(*) FROM relationships"
        }

        metrics = {}

        for key, query in queries.items():
            metrics[key] = connection.execute(query).fetchone()[0]

        return metrics

    finally:
        connection.close()


def get_relationship_distribution():
    """Count executives by relationship category."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                relationship_status,
                COUNT(*) AS total
            FROM relationships
            GROUP BY relationship_status
            ORDER BY total DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def get_top_executive_relationships(limit=10):
    """Find executives with the highest relationship scores."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                e.full_name,
                e.current_title,
                r.relationship_strength,
                r.relationship_status,
                r.last_contact_date
            FROM relationships r
            JOIN executives e
                ON r.executive_id = e.executive_id
            ORDER BY r.relationship_strength DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def get_interaction_activity():
    """Analyze monthly interaction activity."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                strftime('%Y-%m', interaction_date) AS month,
                COUNT(*) AS total_interactions
            FROM interactions
            GROUP BY month
            ORDER BY month
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def get_organization_distribution():
    """Identify organizations with the most executive profiles."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                o.organization_name,
                COUNT(e.executive_id) AS executive_count
            FROM organizations o
            LEFT JOIN executives e
                ON o.organization_id = e.organization_id
            GROUP BY o.organization_id, o.organization_name
            ORDER BY executive_count DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def get_opportunity_pipeline():
    """Analyze candidate matching across opportunities."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                o.role_title,
                o.status,
                COUNT(eo.executive_id) AS candidate_count,
                ROUND(AVG(eo.match_score), 2) AS average_match_score
            FROM opportunities o
            LEFT JOIN executive_opportunities eo
                ON o.opportunity_id = eo.opportunity_id
            GROUP BY o.opportunity_id, o.role_title, o.status
            ORDER BY candidate_count DESC
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()


def get_followup_overview():
    """Identify overdue and upcoming follow-ups."""

    connection = get_connection()

    try:
        results = connection.execute("""
            SELECT
                CASE
                    WHEN next_followup_date < DATE('now')
                        THEN 'Overdue'
                    WHEN next_followup_date = DATE('now')
                        THEN 'Due Today'
                    ELSE 'Upcoming'
                END AS followup_status,
                COUNT(*) AS total
            FROM interactions
            WHERE next_followup_date IS NOT NULL
            GROUP BY followup_status
        """).fetchall()

        return [dict(row) for row in results]

    finally:
        connection.close()

