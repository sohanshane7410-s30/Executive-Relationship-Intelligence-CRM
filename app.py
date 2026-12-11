
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date
from database import get_connection, initialize_database


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Executive Intelligence | Cyber CRM",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CYBERPUNK DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700;800;900&family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --cyan: #00E5FF;
    --purple: #A855F7;
    --pink: #FF3CAC;
    --green: #00F5A0;
    --bg: #050816;
    --panel: #101A32;
    --muted: #A9BAD8;
    --white: #F7FAFF;
}

.stApp {
    background:
        radial-gradient(circle at 8% 3%, rgba(0,229,255,0.13), transparent 30%),
        radial-gradient(circle at 93% 7%, rgba(168,85,247,0.16), transparent 30%),
        linear-gradient(135deg, #050816 0%, #080D1D 52%, #10091F 100%);
    color: var(--white);
    font-family: 'Inter', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(5,8,22,0.75);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stSubheader"] {
    color: #FFFFFF !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: 0.3px;
    text-shadow: 0 0 12px rgba(0,229,255,0.20);
}

p, label, li, span, div {
    color: inherit;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stCaptionContainer"] {
    color: #C1CEE5 !important;
}

.hero {
    padding: 28px 30px;
    margin-bottom: 25px;
    border-radius: 20px;
    background:
        linear-gradient(115deg, rgba(0,229,255,0.10), rgba(168,85,247,0.13)),
        rgba(12,20,42,0.88);
    border: 1px solid rgba(0,229,255,0.40);
    box-shadow:
        0 0 25px rgba(0,229,255,0.08),
        inset 0 0 25px rgba(168,85,247,0.05);
}

.hero-eyebrow {
    color: #00E5FF;
    font-family: 'Orbitron', sans-serif;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
    margin-bottom: 12px;
}

.hero-title {
    font-family: 'Orbitron', sans-serif;
    font-size: clamp(24px, 3.4vw, 38px);
    line-height: 1.25;
    font-weight: 900;
    background: linear-gradient(90deg, #00E5FF, #A855F7, #FF3CAC);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 12px;
}

.hero-subtitle {
    color: #C4D2EC;
    font-size: 14px;
    line-height: 1.7;
}

.section-heading {
    color: #00E5FF !important;
    font-family: 'Orbitron', sans-serif !important;
    font-size: 15px !important;
    letter-spacing: 1px;
    font-weight: 700 !important;
    margin-top: 12px;
    margin-bottom: 12px;
}

section[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at top, rgba(0,229,255,0.11), transparent 35%),
        linear-gradient(180deg, #090E20, #100B23);
    border-right: 1px solid rgba(0,229,255,0.32);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #00E5FF !important;
    font-family: 'Orbitron', sans-serif !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #D9E6FA !important;
}

section[data-testid="stSidebar"] [role="radiogroup"] label {
    border: 1px solid rgba(0,229,255,0.12);
    border-radius: 9px;
    padding: 8px 10px;
    margin: 4px 0;
    background: rgba(16,26,50,0.55);
}

section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    border-color: #00E5FF;
    background: rgba(0,229,255,0.10);
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #111D39, #17112F);
    border: 1px solid rgba(0,229,255,0.35);
    padding: 19px 20px;
    border-radius: 15px;
    box-shadow: 0 0 18px rgba(0,229,255,0.07);
}

[data-testid="stMetricLabel"] {
    color: #B8CAE8 !important;
    font-weight: 700 !important;
}

[data-testid="stMetricValue"] {
    color: #00E5FF !important;
    font-weight: 900 !important;
    text-shadow: 0 0 13px rgba(0,229,255,0.30);
}

div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(95deg, #075DCE, #7134C9) !important;
    color: #FFFFFF !important;
    border: 1px solid #00E5FF !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
    min-height: 42px;
    box-shadow: 0 0 13px rgba(0,229,255,0.12);
    transition: all 0.2s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: linear-gradient(95deg, #00AFCB, #A52AD5) !important;
    color: #FFFFFF !important;
    border-color: #FFFFFF !important;
    box-shadow: 0 0 22px rgba(0,229,255,0.38);
}

div[data-baseweb="input"],
div[data-baseweb="select"],
div[data-baseweb="textarea"] {
    background-color: #101A32 !important;
    border: 1px solid rgba(0,229,255,0.35) !important;
    border-radius: 9px !important;
}

input, textarea {
    color: #FFFFFF !important;
    background-color: #101A32 !important;
}

div[data-baseweb="select"] * {
    color: #FFFFFF !important;
}

div[data-testid="stForm"] {
    background: rgba(13,22,45,0.92);
    border: 1px solid rgba(168,85,247,0.40);
    padding: 22px;
    border-radius: 16px;
    box-shadow: 0 0 20px rgba(168,85,247,0.07);
}

div[data-testid="stExpander"] {
    background: rgba(14,23,46,0.82);
    border: 1px solid rgba(0,229,255,0.25);
    border-radius: 12px;
}

[data-testid="stExpander"] summary {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(0,229,255,0.30);
    border-radius: 12px;
}

button[data-baseweb="tab"] {
    color: #C9D7EF !important;
    font-weight: 700 !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #00E5FF !important;
    border-bottom-color: #00E5FF !important;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: rgba(0,229,255,0.25) !important;
}

[data-testid="stCheckbox"] label,
[data-testid="stRadio"] label {
    color: #E6F0FF !important;
}

.cyber-footer {
    text-align: center;
    color: #8193B5;
    font-size: 11px;
    letter-spacing: 1.5px;
    padding: 22px 5px 8px 5px;
    border-top: 1px solid rgba(0,229,255,0.18);
    margin-top: 30px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

try:
    initialize_database()
except Exception as error:
    st.error("The CRM database could not be initialized.")
    st.code(str(error))
    st.stop()


# ============================================================
# DATABASE HELPERS
# ============================================================

def fetch_all(sql, params=()):
    connection = get_connection()
    try:
        rows = connection.execute(sql, params).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def fetch_one(sql, params=()):
    connection = get_connection()
    try:
        row = connection.execute(sql, params).fetchone()
        return dict(row) if row else None
    finally:
        connection.close()


def execute_query(sql, params=()):
    connection = get_connection()
    try:
        cursor = connection.execute(sql, params)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_executives():
    return fetch_all("""
        SELECT
            e.*,
            o.organization_name,
            o.industry
        FROM executives e
        LEFT JOIN organizations o
            ON e.organization_id = o.organization_id
        ORDER BY e.full_name
    """)


def get_organizations():
    return fetch_all("""
        SELECT *
        FROM organizations
        ORDER BY organization_name
    """)


def get_opportunities():
    return fetch_all("""
        SELECT
            op.*,
            org.organization_name
        FROM opportunities op
        LEFT JOIN organizations org
            ON op.organization_id = org.organization_id
        ORDER BY op.created_at DESC
    """)


def get_relationships():
    return fetch_all("""
        SELECT
            r.*,
            e.full_name,
            e.current_title,
            e.organization_id,
            o.organization_name
        FROM relationships r
        JOIN executives e
            ON r.executive_id = e.executive_id
        LEFT JOIN organizations o
            ON e.organization_id = o.organization_id
        ORDER BY r.relationship_strength DESC
    """)


def get_followups():
    return fetch_all("""
        SELECT
            i.interaction_id,
            i.interaction_type,
            i.interaction_date,
            i.next_followup_date,
            i.notes,
            e.full_name,
            e.current_title
        FROM interactions i
        JOIN executives e
            ON i.executive_id = e.executive_id
        WHERE i.next_followup_date IS NOT NULL
          AND DATE(i.next_followup_date) <= DATE('now')
        ORDER BY i.next_followup_date ASC
    """)


def get_interaction_history():
    return fetch_all("""
        SELECT
            i.interaction_id,
            e.full_name,
            i.interaction_type,
            i.interaction_date,
            i.notes,
            i.next_followup_date
        FROM interactions i
        JOIN executives e
            ON i.executive_id = e.executive_id
        ORDER BY i.interaction_date DESC
    """)


# ============================================================
# EXECUTIVE PROFILE DATA RETRIEVAL
# ============================================================

def get_executive_profile_data(executive_id):

    executive = fetch_one("""
        SELECT
            e.*,
            o.organization_name,
            o.industry,
            o.headquarters,
            o.website
        FROM executives e
        LEFT JOIN organizations o
            ON e.organization_id = o.organization_id
        WHERE e.executive_id = ?
    """, (executive_id,))

    if not executive:
        return None

    interactions = fetch_all("""
        SELECT
            interaction_id,
            interaction_type,
            interaction_date,
            notes,
            next_followup_date
        FROM interactions
        WHERE executive_id = ?
        ORDER BY interaction_date DESC, interaction_id DESC
    """, (executive_id,))

    relationship = fetch_one("""
        SELECT
            relationship_strength,
            relationship_status,
            last_contact_date,
            researcher_notes
        FROM relationships
        WHERE executive_id = ?
    """, (executive_id,))

    opportunities = fetch_all("""
        SELECT
            op.opportunity_id,
            op.role_title,
            op.status AS opportunity_status,
            op.industry AS opportunity_industry,
            org.organization_name,
            eo.match_score,
            eo.match_status
        FROM executive_opportunities eo
        JOIN opportunities op
            ON eo.opportunity_id = op.opportunity_id
        LEFT JOIN organizations org
            ON op.organization_id = org.organization_id
        WHERE eo.executive_id = ?
        ORDER BY eo.match_score DESC
    """, (executive_id,))

    return {
        "executive": executive,
        "interactions": interactions,
        "relationship": relationship,
        "opportunities": opportunities
    }


# ============================================================
# SAFE EXECUTIVE DELETION ENGINE
# ============================================================

def get_executive_link_counts(executive_id):
    return {
        "interactions": fetch_one("""
            SELECT COUNT(*) AS total
            FROM interactions
            WHERE executive_id = ?
        """, (executive_id,))["total"],

        "relationships": fetch_one("""
            SELECT COUNT(*) AS total
            FROM relationships
            WHERE executive_id = ?
        """, (executive_id,))["total"],

        "opportunity_matches": fetch_one("""
            SELECT COUNT(*) AS total
            FROM executive_opportunities
            WHERE executive_id = ?
        """, (executive_id,))["total"]
    }


def delete_executive_safely(executive_id):
    """
    Delete an executive only when no linked records exist.

    Uses a database transaction and rechecks linked records
    immediately before deletion. It never deletes linked records.
    """

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        interactions = connection.execute("""
            SELECT COUNT(*) AS total
            FROM interactions
            WHERE executive_id = ?
        """, (executive_id,)).fetchone()["total"]

        relationships = connection.execute("""
            SELECT COUNT(*) AS total
            FROM relationships
            WHERE executive_id = ?
        """, (executive_id,)).fetchone()["total"]

        opportunity_matches = connection.execute("""
            SELECT COUNT(*) AS total
            FROM executive_opportunities
            WHERE executive_id = ?
        """, (executive_id,)).fetchone()["total"]

        counts = {
            "interactions": interactions,
            "relationships": relationships,
            "opportunity_matches": opportunity_matches
        }

        if any(counts.values()):
            connection.rollback()
            return False, counts

        cursor = connection.execute("""
            DELETE FROM executives
            WHERE executive_id = ?
        """, (executive_id,))

        if cursor.rowcount == 0:
            connection.rollback()
            return False, counts

        connection.commit()
        return True, counts

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ============================================================
# RELATIONSHIP INTELLIGENCE ENGINE
# ============================================================

def calculate_relationship_score(
    interaction_count,
    days_since_last_contact,
    meaningful_interactions
):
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


def relationship_status(score):
    if score >= 80:
        return "Strong"
    if score >= 60:
        return "Established"
    if score >= 30:
        return "Developing"
    return "New"


def refresh_relationship(executive_id):
    summary = fetch_one("""
        SELECT
            COUNT(*) AS interaction_count,
            SUM(
                CASE
                    WHEN interaction_type IN (
                        'Phone Call',
                        'Video Meeting',
                        'In-Person Meeting'
                    )
                    THEN 1 ELSE 0
                END
            ) AS meaningful_count,
            MAX(interaction_date) AS last_contact
        FROM interactions
        WHERE executive_id = ?
    """, (executive_id,))

    interaction_count = summary["interaction_count"] or 0
    meaningful_count = summary["meaningful_count"] or 0
    last_contact = summary["last_contact"]

    days_since_contact = None

    if last_contact:
        result = fetch_one("""
            SELECT CAST(
                julianday('now') - julianday(?) AS INTEGER
            ) AS days
        """, (last_contact,))

        if result and result["days"] is not None:
            days_since_contact = max(0, result["days"])

    score = calculate_relationship_score(
        interaction_count,
        days_since_contact,
        meaningful_count
    )

    status = relationship_status(score)

    execute_query("""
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
        last_contact
    ))

    return score, status


# ============================================================
# UI HELPERS
# ============================================================

def page_header(title, subtitle, icon="◆"):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-eyebrow">
            EXECUTIVE INTELLIGENCE SYSTEM / {icon}
        </div>
        <div class="hero-title">{title}</div>
        <div class="hero-subtitle">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def section_title(title):
    st.markdown(
        f'<div class="section-heading">◆ {title.upper()}</div>',
        unsafe_allow_html=True
    )


def executive_labels(executives):
    return {
        f"{item['full_name']} — {item['current_title'] or 'No title'} "
        f"(ID: {item['executive_id']})": item
        for item in executives
    }


def organization_labels(organizations):
    return {
        item["organization_name"]: item["organization_id"]
        for item in organizations
    }


def show_dataframe(rows):
    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No records available yet.")


def plotly_theme(fig, height=340):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter",
            color="#EAF2FF"
        ),
        title_font=dict(
            family="Inter",
            size=16,
            color="#00E5FF"
        ),
        margin=dict(l=20, r=20, t=55, b=25),
        height=height
    )
    return fig


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown("## 🎯 EXECUTIVE OS")
    st.caption("RELATIONSHIP INTELLIGENCE PLATFORM")
    st.divider()

    page = st.radio(
        "SYSTEM NAVIGATION",
        [
            "Dashboard",
            "Executives",
            "Executive Profile",
            "Organizations",
            "Interactions",
            "Relationships",
            "Opportunities",
            "AI Research Assistant"
        ],
        label_visibility="visible"
    )

    st.divider()
    st.markdown("**SYSTEM STATUS**")
    st.caption("● CRM DATABASE CONNECTED")
    st.caption("● RESEARCH MODULE READY")
    st.caption("● RELATIONSHIP ENGINE ACTIVE")

    st.divider()
    st.caption("EXECUTIVE RELATIONSHIP INTELLIGENCE")
    st.caption("RESEARCH • NETWORK • OPPORTUNITY")


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    page_header(
        "EXECUTIVE INTELLIGENCE",
        "A command center for executive profiles, relationship signals, "
        "leadership opportunities, and research activity.",
        "01"
    )

    metrics = fetch_one("""
        SELECT
            (SELECT COUNT(*) FROM executives) AS executives,
            (SELECT COUNT(*) FROM organizations) AS organizations,
            (SELECT COUNT(*) FROM interactions) AS interactions,
            (SELECT COUNT(*) FROM relationships) AS relationships,
            (SELECT COUNT(*) FROM opportunities) AS opportunities,
            (SELECT COUNT(*) FROM opportunities
                WHERE status = 'Open') AS open_opportunities
    """)

    col1, col2, col3 = st.columns(3)
    col1.metric("EXECUTIVE PROFILES", metrics["executives"])
    col2.metric("ORGANIZATIONS", metrics["organizations"])
    col3.metric("INTERACTIONS", metrics["interactions"])

    col4, col5, col6 = st.columns(3)
    col4.metric("RELATIONSHIPS", metrics["relationships"])
    col5.metric("OPPORTUNITIES", metrics["opportunities"])
    col6.metric("OPEN OPPORTUNITIES", metrics["open_opportunities"])

    st.divider()

    left, right = st.columns(2)

    with left:
        section_title("Relationship strength distribution")

        relationship_data = fetch_all("""
            SELECT
                relationship_status,
                COUNT(*) AS total
            FROM relationships
            GROUP BY relationship_status
        """)

        if relationship_data:
            df = pd.DataFrame(relationship_data)
            fig = px.pie(
                df,
                names="relationship_status",
                values="total",
                hole=0.58,
                color_discrete_sequence=[
                    "#00E5FF",
                    "#A855F7",
                    "#FF3CAC",
                    "#00F5A0"
                ]
            )
            st.plotly_chart(
                plotly_theme(fig),
                use_container_width=True
            )
        else:
            st.info("Relationship analytics will appear after records are created.")

    with right:
        section_title("Opportunity pipeline")

        pipeline = fetch_all("""
            SELECT
                status,
                COUNT(*) AS total
            FROM opportunities
            GROUP BY status
        """)

        if pipeline:
            df = pd.DataFrame(pipeline)
            fig = px.bar(
                df,
                x="status",
                y="total",
                color="status",
                color_discrete_sequence=[
                    "#00E5FF",
                    "#A855F7",
                    "#FF3CAC"
                ],
                text="total"
            )
            st.plotly_chart(
                plotly_theme(fig),
                use_container_width=True
            )
        else:
            st.info("No opportunities have been created yet.")

    st.divider()
    section_title("Top executive relationships")

    top_relationships = fetch_all("""
        SELECT
            e.full_name,
            e.current_title,
            o.organization_name,
            r.relationship_strength,
            r.relationship_status,
            r.last_contact_date
        FROM relationships r
        JOIN executives e
            ON r.executive_id = e.executive_id
        LEFT JOIN organizations o
            ON e.organization_id = o.organization_id
        ORDER BY r.relationship_strength DESC
        LIMIT 10
    """)

    show_dataframe(top_relationships)

    st.divider()
    section_title("Follow-ups due")

    followups = get_followups()

    if followups:
        show_dataframe(followups)
    else:
        st.success("No overdue or due-today follow-ups.")


# ============================================================
# EXECUTIVES
# ============================================================

elif page == "Executives":

    page_header(
        "EXECUTIVE PROFILES",
        "Build a structured intelligence database of senior leaders "
        "and exceptional professional talent.",
        "02"
    )

    organizations = get_organizations()
    org_map = organization_labels(organizations)

    with st.expander("＋ REGISTER A NEW EXECUTIVE", expanded=True):

        with st.form("add_executive_form"):

            col1, col2 = st.columns(2)

            with col1:
                full_name = st.text_input("Full name")
                current_title = st.text_input("Current title")
                location = st.text_input("Location")

            with col2:
                org_choice = st.selectbox(
                    "Organization",
                    ["Not specified"] + list(org_map.keys())
                )
                years_experience = st.number_input(
                    "Years of experience",
                    min_value=0,
                    max_value=70,
                    value=0
                )
                linkedin_url = st.text_input("LinkedIn profile URL")

            professional_summary = st.text_area(
                "Professional summary, expertise, and documented achievements",
                height=130
            )

            submitted = st.form_submit_button(
                "SAVE EXECUTIVE PROFILE",
                use_container_width=True
            )

            if submitted:
                if not full_name.strip():
                    st.error("Executive name is required.")
                else:
                    organization_id = org_map.get(org_choice)

                    execute_query("""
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
                        full_name.strip(),
                        current_title.strip() or None,
                        organization_id,
                        location.strip() or None,
                        int(years_experience),
                        professional_summary.strip() or None,
                        linkedin_url.strip() or None
                    ))

                    st.success("Executive profile successfully saved.")
                    st.rerun()

    st.divider()
    section_title("Executive talent database")

    search = st.text_input(
        "Search by executive name, title, organization, or industry",
        key="executive_search"
    )

    all_executives = get_executives()

    visible_executives = all_executives

    if search.strip():
        keyword = search.lower().strip()
        visible_executives = [
            item for item in all_executives
            if keyword in " ".join(
                str(value or "") for value in item.values()
            ).lower()
        ]

    show_dataframe(visible_executives)

    # ========================================================
    # EDIT EXISTING EXECUTIVE PROFILE
    # ========================================================

    st.divider()
    section_title("Edit executive profile")

    if not all_executives:
        st.info("Register an executive before using the profile editor.")

    else:
        if visible_executives:
            edit_options = executive_labels(visible_executives)

            selected_edit_label = st.selectbox(
                "Select an executive profile to edit",
                list(edit_options.keys()),
                key="edit_executive_selection"
            )

            selected_edit_executive = edit_options[selected_edit_label]
            selected_id = selected_edit_executive["executive_id"]

            with st.expander("OPEN EXECUTIVE PROFILE EDITOR", expanded=True):

                st.caption(
                    f"Editing executive record ID: {selected_id}"
                )

                existing_org_name = (
                    selected_edit_executive.get("organization_name") or
                    "Not specified"
                )

                organization_choices = (
                    ["Not specified"] + list(org_map.keys())
                )

                if existing_org_name not in organization_choices:
                    organization_choices.append(existing_org_name)

                selected_org_index = organization_choices.index(
                    existing_org_name
                )

                with st.form(f"edit_executive_form_{selected_id}"):

                    edit_col1, edit_col2 = st.columns(2)

                    with edit_col1:
                        edited_name = st.text_input(
                            "Full name",
                            value=selected_edit_executive.get("full_name") or "",
                            key=f"edit_name_{selected_id}"
                        )

                        edited_title = st.text_input(
                            "Current title",
                            value=selected_edit_executive.get("current_title") or "",
                            key=f"edit_title_{selected_id}"
                        )

                        edited_location = st.text_input(
                            "Location",
                            value=selected_edit_executive.get("location") or "",
                            key=f"edit_location_{selected_id}"
                        )

                    with edit_col2:
                        edited_org = st.selectbox(
                            "Organization",
                            organization_choices,
                            index=selected_org_index,
                            key=f"edit_org_{selected_id}"
                        )

                        existing_experience = (
                            selected_edit_executive.get("years_experience") or 0
                        )

                        edited_experience = st.number_input(
                            "Years of experience",
                            min_value=0,
                            max_value=70,
                            value=min(max(int(existing_experience), 0), 70),
                            key=f"edit_experience_{selected_id}"
                        )

                        edited_linkedin = st.text_input(
                            "LinkedIn profile URL",
                            value=selected_edit_executive.get("linkedin_url") or "",
                            key=f"edit_linkedin_{selected_id}"
                        )

                    edited_summary = st.text_area(
                        "Professional summary, expertise, and documented achievements",
                        value=(
                            selected_edit_executive.get("professional_summary")
                            or ""
                        ),
                        height=150,
                        key=f"edit_summary_{selected_id}"
                    )

                    save_changes = st.form_submit_button(
                        "SAVE PROFILE CHANGES",
                        use_container_width=True
                    )

                    if save_changes:

                        if not edited_name.strip():
                            st.error("Executive name is required.")

                        else:
                            edited_organization_id = org_map.get(edited_org)

                            if (
                                edited_org == existing_org_name
                                and edited_org not in org_map
                            ):
                                edited_organization_id = (
                                    selected_edit_executive.get(
                                        "organization_id"
                                    )
                                )

                            execute_query("""
                                UPDATE executives
                                SET
                                    full_name = ?,
                                    current_title = ?,
                                    organization_id = ?,
                                    location = ?,
                                    years_experience = ?,
                                    professional_summary = ?,
                                    linkedin_url = ?
                                WHERE executive_id = ?
                            """, (
                                edited_name.strip(),
                                edited_title.strip() or None,
                                edited_organization_id,
                                edited_location.strip() or None,
                                int(edited_experience),
                                edited_summary.strip() or None,
                                edited_linkedin.strip() or None,
                                selected_id
                            ))

                            st.success(
                                f"Executive profile updated successfully: "
                                f"{edited_name.strip()}."
                            )

                            st.rerun()

        else:
            st.warning(
                "No executives match your search. Clear the search field "
                "to select a profile for editing."
            )

    # ========================================================
    # SAFE EXECUTIVE DELETION
    # ========================================================

    st.divider()
    section_title("Delete executive profile")

    st.warning(
        "Safety protection: an executive cannot be deleted while "
        "interactions, relationship records, or opportunity matches "
        "are linked to the profile."
    )

    if not all_executives:
        st.info("There are no executive profiles available to delete.")

    elif visible_executives:

        delete_options = executive_labels(visible_executives)

        selected_delete_label = st.selectbox(
            "Select an executive profile to inspect for deletion",
            list(delete_options.keys()),
            key="delete_executive_selection"
        )

        selected_delete_executive = delete_options[selected_delete_label]
        delete_executive_id = selected_delete_executive["executive_id"]

        st.markdown("#### Linked-record inspection")

        link_counts = get_executive_link_counts(delete_executive_id)

        count_col1, count_col2, count_col3 = st.columns(3)

        count_col1.metric(
            "INTERACTIONS",
            link_counts["interactions"]
        )

        count_col2.metric(
            "RELATIONSHIP RECORDS",
            link_counts["relationships"]
        )

        count_col3.metric(
            "OPPORTUNITY MATCHES",
            link_counts["opportunity_matches"]
        )

        has_linked_records = any(link_counts.values())

        if has_linked_records:

            st.error(
                "DELETION BLOCKED — This executive has linked records. "
                "The CRM will not delete this profile or any associated data."
            )

            st.info(
                "To protect your research history, first review the linked "
                "records. This deletion operation will not remove them."
            )

        else:

            st.success(
                "No linked records were found. This profile is eligible "
                "for deletion."
            )

            confirm_delete = st.checkbox(
                f"I understand that I am deleting the executive profile "
                f"'{selected_delete_executive['full_name']}' "
                f"(ID: {delete_executive_id}).",
                key=f"confirm_delete_executive_{delete_executive_id}"
            )

            if st.button(
                "DELETE EXECUTIVE PROFILE",
                key=f"delete_executive_button_{delete_executive_id}",
                use_container_width=True,
                type="primary"
            ):

                if not confirm_delete:
                    st.error(
                        "Please tick the confirmation checkbox before deleting."
                    )

                else:
                    try:
                        deleted, final_counts = delete_executive_safely(
                            delete_executive_id
                        )

                        if deleted:
                            st.success(
                                "Executive profile successfully deleted. "
                                "No linked records were deleted."
                            )

                            st.rerun()

                        else:
                            st.error(
                                "Deletion was blocked because linked records "
                                "were detected during the final database check."
                            )

                            st.write("Updated linked-record counts:")
                            st.json(final_counts)

                    except Exception as error:
                        st.error(
                            "The executive profile could not be deleted. "
                            "The database transaction was rolled back."
                        )
                        st.code(str(error))

    else:
        st.warning(
            "No executives match your search. Clear the search field "
            "to select a profile for deletion."
        )


# ============================================================
# EXECUTIVE PROFILE PAGE
# ============================================================

elif page == "Executive Profile":

    page_header(
        "EXECUTIVE PROFILE INTELLIGENCE",
        "Explore professional backgrounds, relationship history, "
        "research interactions, and leadership opportunity matches.",
        "08"
    )

    executives = get_executives()

    if not executives:
        st.warning(
            "No executive profiles are available. Register an executive first."
        )

    else:
        executive_options = executive_labels(executives)

        selected_label = st.selectbox(
            "SELECT EXECUTIVE PROFILE",
            list(executive_options.keys()),
            key="detailed_profile_selection"
        )

        selected_executive = executive_options[selected_label]
        executive_id = selected_executive["executive_id"]

        profile_data = get_executive_profile_data(executive_id)

        if not profile_data:
            st.error("The selected executive profile could not be found.")

        else:
            executive = profile_data["executive"]
            interactions = profile_data["interactions"]
            relationship = profile_data["relationship"]
            opportunities = profile_data["opportunities"]

            # ------------------------------------------------
            # PROFESSIONAL IDENTITY
            # ------------------------------------------------

            st.divider()
            st.markdown("## 👤 PROFESSIONAL IDENTITY")
            st.markdown(f"### {executive['full_name']}")

            st.markdown(
                f"**{executive.get('current_title') or 'Title not provided'}**"
            )

            st.caption(
                executive.get("organization_name") or "Organization not provided"
            )

            identity_col1, identity_col2, identity_col3 = st.columns(3)

            identity_col1.metric(
                "YEARS OF EXPERIENCE",
                executive.get("years_experience") or 0
            )

            identity_col2.metric(
                "LOCATION",
                executive.get("location") or "Not provided"
            )

            identity_col3.metric(
                "INDUSTRY",
                executive.get("industry") or "Not provided"
            )

            st.divider()

            # ------------------------------------------------
            # PROFESSIONAL BACKGROUND
            # ------------------------------------------------

            st.markdown("## 🧠 PROFESSIONAL BACKGROUND")

            st.write(
                executive.get("professional_summary")
                or "No professional summary has been recorded."
            )

            profile_col1, profile_col2 = st.columns(2)

            with profile_col1:
                st.markdown("**ORGANIZATION DETAILS**")

                st.write(
                    "Organization: "
                    + str(executive.get("organization_name") or "Not provided")
                )

                st.write(
                    "Industry: "
                    + str(executive.get("industry") or "Not provided")
                )

                st.write(
                    "Headquarters: "
                    + str(executive.get("headquarters") or "Not provided")
                )

            with profile_col2:
                st.markdown("**PROFESSIONAL LINKS**")

                linkedin_url = executive.get("linkedin_url")
                organization_website = executive.get("website")

                if linkedin_url:
                    st.markdown(f"[Open LinkedIn profile]({linkedin_url})")
                else:
                    st.write("LinkedIn profile: Not provided")

                if organization_website:
                    st.markdown(
                        f"[Open organization website]({organization_website})"
                    )
                else:
                    st.write("Organization website: Not provided")

            st.divider()

            # ------------------------------------------------
            # RELATIONSHIP INTELLIGENCE
            # ------------------------------------------------

            st.markdown("## 💜 RELATIONSHIP INTELLIGENCE")

            if relationship:

                relationship_col1, relationship_col2, relationship_col3 = st.columns(3)

                relationship_col1.metric(
                    "RELATIONSHIP STRENGTH",
                    f"{relationship.get('relationship_strength') or 0}/100"
                )

                relationship_col2.metric(
                    "RELATIONSHIP STATUS",
                    relationship.get("relationship_status") or "New"
                )

                relationship_col3.metric(
                    "TOTAL INTERACTIONS",
                    len(interactions)
                )

                st.write(
                    "**Last contact:** "
                    + str(relationship.get("last_contact_date") or "Not recorded")
                )

                researcher_notes = relationship.get("researcher_notes")

                if researcher_notes:
                    st.markdown("**Researcher notes**")
                    st.write(researcher_notes)

            else:
                st.info(
                    "No relationship record exists for this executive yet."
                )

                if st.button(
                    "CALCULATE RELATIONSHIP STRENGTH",
                    key=f"profile_refresh_relationship_{executive_id}"
                ):
                    score, status = refresh_relationship(executive_id)

                    st.success(
                        f"Relationship updated: {score}/100 — {status}"
                    )

                    st.rerun()

            st.caption(
                "Relationship strength is a heuristic based on recorded "
                "interactions. It does not indicate willingness to change jobs."
            )

            st.divider()

            # ------------------------------------------------
            # INTERACTION HISTORY
            # ------------------------------------------------

            st.markdown("## 📡 INTERACTION HISTORY")

            if interactions:

                st.caption(
                    f"{len(interactions)} recorded professional interactions"
                )

                for interaction in interactions:

                    interaction_type = (
                        interaction.get("interaction_type") or "Interaction"
                    )

                    interaction_date = (
                        interaction.get("interaction_date") or "Date unavailable"
                    )

                    with st.expander(
                        f"{interaction_date}  |  {interaction_type}"
                    ):

                        st.markdown("**Interaction notes**")

                        st.write(
                            interaction.get("notes") or "No notes recorded."
                        )

                        st.write(
                            "**Next follow-up:** "
                            + str(
                                interaction.get("next_followup_date")
                                or "Not scheduled"
                            )
                        )

                        st.caption(
                            f"Interaction record ID: "
                            f"{interaction.get('interaction_id')}"
                        )

            else:
                st.info(
                    "No interactions have been recorded for this executive."
                )

            st.divider()

            # ------------------------------------------------
            # LEADERSHIP OPPORTUNITY MATCHES
            # ------------------------------------------------

            st.markdown("## 🎯 LEADERSHIP OPPORTUNITY MATCHES")

            if opportunities:

                st.caption(
                    f"{len(opportunities)} linked leadership opportunities"
                )

                show_dataframe(opportunities)

            else:
                st.info(
                    "This executive is not currently linked to any leadership opportunities."
                )

            st.divider()

            # ------------------------------------------------
            # PROFILE INTELLIGENCE SUMMARY
            # ------------------------------------------------

            st.markdown("## ⚡ PROFILE INTELLIGENCE SUMMARY")

            summary_col1, summary_col2, summary_col3 = st.columns(3)

            summary_col1.metric(
                "RECORDED INTERACTIONS",
                len(interactions)
            )

            summary_col2.metric(
                "OPPORTUNITY MATCHES",
                len(opportunities)
            )

            summary_col3.metric(
                "PROFILE ID",
                executive_id
            )

            st.success(
                "Executive profile loaded successfully. "
                "The displayed information comes from records stored in your CRM."
            )


# ============================================================
# ORGANIZATIONS
# ============================================================

elif page == "Organizations":

    page_header(
        "ORGANIZATION INTELLIGENCE",
        "Map companies, institutions, industries, and organizations "
        "connected to your executive network.",
        "03"
    )

    with st.expander("＋ ADD ORGANIZATION", expanded=True):

        with st.form("add_organization_form"):

            col1, col2 = st.columns(2)

            with col1:
                organization_name = st.text_input("Organization name")
                industry = st.text_input("Industry")

            with col2:
                headquarters = st.text_input("Headquarters")
                website = st.text_input("Website")

            submitted = st.form_submit_button(
                "SAVE ORGANIZATION",
                use_container_width=True
            )

            if submitted:
                if not organization_name.strip():
                    st.error("Organization name is required.")
                else:
                    execute_query("""
                        INSERT INTO organizations (
                            organization_name,
                            industry,
                            headquarters,
                            website
                        )
                        VALUES (?, ?, ?, ?)
                    """, (
                        organization_name.strip(),
                        industry.strip() or None,
                        headquarters.strip() or None,
                        website.strip() or None
                    ))

                    st.success("Organization successfully added.")
                    st.rerun()

    st.divider()
    section_title("Organization directory")

    organizations = get_organizations()
    show_dataframe(organizations)


# ============================================================
# INTERACTIONS
# ============================================================

elif page == "Interactions":

    page_header(
        "INTERACTION TRACKING",
        "Record professional conversations, meetings, communications, "
        "and follow-up commitments.",
        "04"
    )

    executives = get_executives()
    options = executive_labels(executives)

    if not executives:
        st.warning("Register an executive before recording an interaction.")

    else:
        with st.expander("＋ RECORD A NEW INTERACTION", expanded=True):

            with st.form("add_interaction_form"):

                selected_name = st.selectbox(
                    "Executive",
                    list(options.keys())
                )

                interaction_type = st.selectbox(
                    "Interaction type",
                    [
                        "Email",
                        "Phone Call",
                        "Video Meeting",
                        "In-Person Meeting",
                        "LinkedIn Message",
                        "Other"
                    ]
                )

                interaction_date = st.date_input(
                    "Interaction date",
                    value=date.today()
                )

                notes = st.text_area(
                    "Interaction notes",
                    height=130
                )

                add_followup = st.checkbox("Schedule a follow-up")

                followup_date = None

                if add_followup:
                    followup_date = st.date_input(
                        "Next follow-up date",
                        value=date.today()
                    )

                submitted = st.form_submit_button(
                    "SAVE INTERACTION",
                    use_container_width=True
                )

                if submitted:
                    if not notes.strip():
                        st.error("Please enter interaction notes.")
                    else:
                        executive_id = options[selected_name]["executive_id"]

                        execute_query("""
                            INSERT INTO interactions (
                                executive_id,
                                interaction_type,
                                interaction_date,
                                notes,
                                next_followup_date
                            )
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            executive_id,
                            interaction_type,
                            interaction_date.isoformat(),
                            notes.strip(),
                            followup_date.isoformat()
                            if followup_date else None
                        ))

                        score, status = refresh_relationship(executive_id)

                        st.success(
                            f"Interaction saved. Relationship score refreshed: "
                            f"{score}/100 ({status})."
                        )
                        st.rerun()

    st.divider()
    section_title("Interaction history")

    interaction_history = get_interaction_history()
    show_dataframe(interaction_history)


# ============================================================
# RELATIONSHIPS
# ============================================================

elif page == "Relationships":

    page_header(
        "RELATIONSHIP INTELLIGENCE",
        "Understand relationship activity using recorded interactions, "
        "contact recency, and meaningful professional conversations.",
        "05"
    )

    executives = get_executives()
    options = executive_labels(executives)

    if executives:
        with st.form("refresh_relationship_form"):

            selected_name = st.selectbox(
                "Select executive",
                list(options.keys())
            )

            submitted = st.form_submit_button(
                "CALCULATE RELATIONSHIP STRENGTH",
                use_container_width=True
            )

            if submitted:
                executive_id = options[selected_name]["executive_id"]
                score, status = refresh_relationship(executive_id)

                st.success(
                    f"Relationship intelligence updated: {score}/100 — {status}"
                )
                st.rerun()
    else:
        st.info("Add executive profiles to begin relationship analysis.")

    st.divider()
    section_title("Relationship intelligence database")

    relationships = get_relationships()

    if relationships:
        show_dataframe(relationships)

        df = pd.DataFrame(relationships)

        fig = px.bar(
            df,
            x="full_name",
            y="relationship_strength",
            color="relationship_status",
            text="relationship_strength",
            range_y=[0, 100],
            color_discrete_sequence=[
                "#00E5FF",
                "#A855F7",
                "#FF3CAC",
                "#00F5A0"
            ]
        )

        st.plotly_chart(
            plotly_theme(fig, height=420),
            use_container_width=True
        )
    else:
        st.info(
            "No relationship records yet. Record interactions and "
            "calculate relationship strength."
        )

    st.caption(
        "Research note: Relationship scores are heuristic indicators "
        "based on recorded interactions and recency. They do not measure "
        "an executive's interest in changing jobs or willingness to accept "
        "an opportunity."
    )


# ============================================================
# OPPORTUNITIES
# ============================================================

elif page == "Opportunities":

    page_header(
        "LEADERSHIP OPPORTUNITIES",
        "Manage executive search assignments, leadership requirements, "
        "and researcher-entered executive-opportunity matches.",
        "06"
    )

    organizations = get_organizations()
    org_map = organization_labels(organizations)

    with st.expander("＋ CREATE LEADERSHIP OPPORTUNITY", expanded=True):

        with st.form("add_opportunity_form"):

            role_title = st.text_input("Leadership role title")

            org_choice = st.selectbox(
                "Client organization",
                ["Not specified"] + list(org_map.keys())
            )

            col1, col2 = st.columns(2)

            with col1:
                industry = st.text_input("Industry")

            with col2:
                seniority_level = st.selectbox(
                    "Seniority level",
                    [
                        "C-Level",
                        "President",
                        "Vice President",
                        "Director",
                        "Senior Director",
                        "Other"
                    ]
                )

            role_description = st.text_area(
                "Role description and key requirements",
                height=130
            )

            submitted = st.form_submit_button(
                "CREATE OPPORTUNITY",
                use_container_width=True
            )

            if submitted:
                if not role_title.strip():
                    st.error("Role title is required.")
                else:
                    execute_query("""
                        INSERT INTO opportunities (
                            role_title,
                            organization_id,
                            industry,
                            seniority_level,
                            role_description,
                            status
                        )
                        VALUES (?, ?, ?, ?, ?, 'Open')
                    """, (
                        role_title.strip(),
                        org_map.get(org_choice),
                        industry.strip() or None,
                        seniority_level,
                        role_description.strip() or None
                    ))

                    st.success("Leadership opportunity created.")
                    st.rerun()

    st.divider()
    section_title("Opportunity portfolio")

    opportunities = get_opportunities()

    if not opportunities:
        st.info("No leadership opportunities have been created yet.")

    else:
        opportunity_options = {
            f"{item['role_title']} — ID {item['opportunity_id']}": item
            for item in opportunities
        }

        selected_opportunity_name = st.selectbox(
            "Select opportunity",
            list(opportunity_options.keys())
        )

        selected_opportunity = opportunity_options[
            selected_opportunity_name
        ]

        st.markdown("#### Opportunity details")

        col1, col2 = st.columns(2)

        with col1:
            st.write(
                "**Organization:** "
                + str(selected_opportunity["organization_name"] or "Not specified")
            )
            st.write(
                "**Industry:** "
                + str(selected_opportunity["industry"] or "Not specified")
            )

        with col2:
            st.write(
                "**Seniority:** "
                + str(selected_opportunity["seniority_level"] or "Not specified")
            )
            st.write(
                "**Status:** "
                + str(selected_opportunity["status"])
            )

        with st.form("update_opportunity_status_form"):

            current_status = selected_opportunity["status"]
            status_options = ["Open", "On Hold", "Closed"]

            new_status = st.selectbox(
                "Change opportunity status",
                status_options,
                index=(
                    status_options.index(current_status)
                    if current_status in status_options else 0
                )
            )

            update_status = st.form_submit_button("UPDATE STATUS")

            if update_status:
                execute_query("""
                    UPDATE opportunities
                    SET status = ?
                    WHERE opportunity_id = ?
                """, (
                    new_status,
                    selected_opportunity["opportunity_id"]
                ))

                st.success("Opportunity status updated.")
                st.rerun()

        st.divider()
        section_title("Match an executive to this opportunity")

        executives = get_executives()
        executive_option_map = executive_labels(executives)

        if executives:
            with st.form("match_executive_form"):

                selected_executive_name = st.selectbox(
                    "Executive",
                    list(executive_option_map.keys())
                )

                match_score = st.slider(
                    "Researcher-assessed alignment score",
                    min_value=0,
                    max_value=100,
                    value=50
                )

                match_submitted = st.form_submit_button(
                    "SAVE EXECUTIVE MATCH",
                    use_container_width=True
                )

                if match_submitted:
                    executive_id = executive_option_map[
                        selected_executive_name
                    ]["executive_id"]

                    execute_query("""
                        INSERT INTO executive_opportunities (
                            executive_id,
                            opportunity_id,
                            match_score,
                            match_status
                        )
                        VALUES (?, ?, ?, 'Under Review')
                        ON CONFLICT(executive_id, opportunity_id)
                        DO UPDATE SET
                            match_score = excluded.match_score,
                            match_status = 'Under Review'
                    """, (
                        executive_id,
                        selected_opportunity["opportunity_id"],
                        match_score
                    ))

                    st.success("Executive match saved.")
                    st.rerun()

        else:
            st.info("Create executive profiles before matching candidates.")

        st.divider()
        section_title("Matched executives")

        matches = fetch_all("""
            SELECT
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
        """, (selected_opportunity["opportunity_id"],))

        show_dataframe(matches)

        st.caption(
            "Match scores are researcher-entered prioritization indicators, "
            "not validated predictions or automated hiring decisions."
        )


# ============================================================
# AI EXECUTIVE RESEARCH ASSISTANT
# ============================================================

elif page == "AI Research Assistant":

    page_header(
        "AI RESEARCH INTELLIGENCE",
        "Generate structured executive research reports and targeted "
        "verification questions using the information recorded in your CRM.",
        "07"
    )

    executives = get_executives()
    opportunities = get_opportunities()

    if not executives:
        st.warning(
            "No executive profiles are available. Add an executive profile first."
        )

    else:
        options = executive_labels(executives)

        selected_name = st.selectbox(
            "Select executive",
            list(options.keys())
        )

        selected_executive = options[selected_name]

        opportunity_options = {
            "No specific opportunity": None
        }

        for opportunity in opportunities:
            label = (
                f"{opportunity['role_title']} "
                f"(ID: {opportunity['opportunity_id']})"
            )
            opportunity_options[label] = opportunity

        selected_opportunity_name = st.selectbox(
            "Compare against leadership opportunity",
            list(opportunity_options.keys())
        )

        selected_opportunity = opportunity_options[
            selected_opportunity_name
        ]

        st.divider()
        section_title("Selected executive profile")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Name:**", selected_executive["full_name"])
            st.write("**Title:**", selected_executive["current_title"] or "Not provided")
            st.write(
                "**Organization:**",
                selected_executive["organization_name"] or "Not provided"
            )
            st.write(
                "**Industry:**",
                selected_executive["industry"] or "Not provided"
            )

        with col2:
            st.write(
                "**Experience:**",
                selected_executive["years_experience"] or "Not provided"
            )
            st.write(
                "**Location:**",
                selected_executive["location"] or "Not provided"
            )
            st.write(
                "**LinkedIn:**",
                selected_executive["linkedin_url"] or "Not provided"
            )

        st.write(
            "**Professional summary:**",
            selected_executive["professional_summary"] or "Not provided"
        )

        opportunity_data = selected_opportunity or {}

        st.divider()
        section_title("AI research operations")

        report_col, questions_col = st.columns(2)

        with report_col:
            generate_report = st.button(
                "GENERATE EXECUTIVE INTELLIGENCE REPORT",
                use_container_width=True
            )

        with questions_col:
            generate_questions = st.button(
                "GENERATE RESEARCH QUESTIONS",
                use_container_width=True
            )

        profile_data = {
            "full_name": selected_executive["full_name"],
            "current_title": selected_executive["current_title"],
            "organization": selected_executive["organization_name"],
            "industry": selected_executive["industry"],
            "location": selected_executive["location"],
            "years_experience": selected_executive["years_experience"],
            "professional_summary": selected_executive["professional_summary"],
            "linkedin_url": selected_executive["linkedin_url"]
        }

        if generate_report:
            try:
                from ai_research import generate_executive_report

                with st.spinner("Generating evidence-based executive report..."):
                    report = generate_executive_report(
                        profile_data,
                        opportunity_data
                    )

                st.session_state["executive_report"] = report

            except Exception as error:
                st.error(
                    "Report generation failed. Check your AI research "
                    "configuration and verify that the required service is available."
                )
                st.caption(str(error))

        if generate_questions:
            try:
                from ai_research import generate_research_questions

                with st.spinner("Generating targeted research questions..."):
                    questions = generate_research_questions(profile_data)

                st.session_state["research_questions"] = questions

            except Exception as error:
                st.error(
                    "Question generation failed. Check your AI research "
                    "configuration and verify that the required service is available."
                )
                st.caption(str(error))

        if st.session_state.get("executive_report"):
            st.divider()
            section_title("Executive intelligence report")

            report = st.session_state["executive_report"]

            st.markdown(report)

            st.download_button(
                "DOWNLOAD EXECUTIVE REPORT",
                data=report,
                file_name="executive_intelligence_report.txt",
                mime="text/plain",
                use_container_width=True
            )

        if st.session_state.get("research_questions"):
            st.divider()
            section_title("Targeted research questions")

            questions = st.session_state["research_questions"]

            st.markdown(questions)

            st.download_button(
                "DOWNLOAD RESEARCH QUESTIONS",
                data=questions,
                file_name="executive_research_questions.txt",
                mime="text/plain",
                use_container_width=True
            )

    st.caption(
        "AI research output is an aid to professional investigation. "
        "It is not a verified background check, final hiring recommendation, "
        "or evidence of an executive's willingness to change jobs."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="cyber-footer">
    EXECUTIVE RELATIONSHIP INTELLIGENCE CRM
    <br>
    RESEARCH • RELATIONSHIPS • LEADERSHIP • INTELLIGENCE
</div>
""", unsafe_allow_html=True)
