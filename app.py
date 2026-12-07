
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

from database import get_connection, initialize_database


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Executive Relationship Intelligence CRM",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM DESIGN
# ============================================================

st.markdown("""
<style>
    .stApp {
        background: #080d1a;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background: #0d1425;
        border-right: 1px solid #202b42;
    }

    [data-testid="stMetric"] {
        background: #111c30;
        border: 1px solid #263650;
        padding: 18px;
        border-radius: 12px;
    }

    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #e2e8f0;
    }

    .sub-title {
        color: #94a3b8;
        font-size: 14px;
    }

    div.stButton > button {
        background: #635bff;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
    }

    div.stButton > button:hover {
        background: #5148e5;
        color: white;
    }

    div[data-testid="stForm"] {
        background: #101a2c;
        border: 1px solid #263650;
        padding: 20px;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

initialize_database()


def fetch_all(query, params=()):
    connection = get_connection()
    try:
        result = connection.execute(query, params).fetchall()
        return [dict(row) for row in result]
    finally:
        connection.close()


def execute_query(query, params=()):
    connection = get_connection()
    try:
        cursor = connection.execute(query, params)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def dataframe_query(query, params=()):
    connection = get_connection()
    try:
        return pd.read_sql_query(query, connection, params=params)
    finally:
        connection.close()


# ============================================================
# DATA RETRIEVAL
# ============================================================

def get_all_executives():
    return fetch_all("""
        SELECT
            e.*,
            o.organization_name,
            o.industry
        FROM executives e
        LEFT JOIN organizations o
            ON e.organization_id = o.organization_id
        ORDER BY e.executive_id DESC
    """)


def get_all_organizations():
    return fetch_all("""
        SELECT *
        FROM organizations
        ORDER BY organization_id DESC
    """)


def get_all_opportunities():
    return fetch_all("""
        SELECT
            p.*,
            o.organization_name
        FROM opportunities p
        LEFT JOIN organizations o
            ON p.organization_id = o.organization_id
        ORDER BY p.opportunity_id DESC
    """)


def get_all_relationships():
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


# ============================================================
# RELATIONSHIP INTELLIGENCE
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


def get_relationship_status(score):
    if score >= 80:
        return "Strong"
    elif score >= 60:
        return "Established"
    elif score >= 30:
        return "Developing"
    return "New"


def refresh_relationship(executive_id):
    interactions = fetch_all("""
        SELECT interaction_type, interaction_date
        FROM interactions
        WHERE executive_id = ?
        ORDER BY interaction_date DESC
    """, (executive_id,))

    interaction_count = len(interactions)

    meaningful_types = [
        "Phone Call",
        "Video Meeting",
        "In-Person Meeting"
    ]

    meaningful_count = sum(
        1 for item in interactions
        if item["interaction_type"] in meaningful_types
    )

    last_contact = (
        interactions[0]["interaction_date"]
        if interactions else None
    )

    days_since_contact = None

    if last_contact:
        days = fetch_all("""
            SELECT CAST(
                julianday('now') - julianday(?) AS INTEGER
            ) AS days
        """, (last_contact,))

        days_since_contact = max(0, days[0]["days"]) if days else None

    score = calculate_relationship_score(
        interaction_count,
        days_since_contact,
        meaningful_count
    )

    status = get_relationship_status(score)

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
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown("## 🎯 Executive Intelligence")
    st.caption("Relationship Management Platform")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Executives",
            "Organizations",
            "Interactions",
            "Relationships",
            "Opportunities",
            "AI Research Assistant"
        ]
    )

    st.divider()
    st.caption("Executive Relationship Intelligence CRM")
    st.caption("Research • Relationships • Opportunities")


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    st.markdown(
        '<div class="main-title">Executive Intelligence Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">Your executive relationship and opportunity overview</div>',
        unsafe_allow_html=True
    )

    st.write("")

    overview = fetch_all("""
        SELECT
            (SELECT COUNT(*) FROM executives) AS executives,
            (SELECT COUNT(*) FROM organizations) AS organizations,
            (SELECT COUNT(*) FROM interactions) AS interactions,
            (SELECT COUNT(*) FROM opportunities) AS opportunities,
            (SELECT COUNT(*) FROM relationships) AS relationships,
            (SELECT COUNT(*) FROM opportunities
             WHERE status = 'Open') AS open_opportunities
    """)[0]

    c1, c2, c3 = st.columns(3)

    c1.metric("Executive Profiles", overview["executives"])
    c2.metric("Organizations", overview["organizations"])
    c3.metric("Interactions", overview["interactions"])

    c4, c5, c6 = st.columns(3)

    c4.metric("Relationships", overview["relationships"])
    c5.metric("Total Opportunities", overview["opportunities"])
    c6.metric("Open Opportunities", overview["open_opportunities"])

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Relationship Strength Distribution")

        relationship_data = dataframe_query("""
            SELECT relationship_status, COUNT(*) AS total
            FROM relationships
            GROUP BY relationship_status
        """)

        if not relationship_data.empty:
            fig = px.pie(
                relationship_data,
                names="relationship_status",
                values="total",
                hole=0.55,
                title="Relationship Categories"
            )
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No relationship records yet.")

    with right:
        st.subheader("Opportunity Pipeline")

        pipeline = dataframe_query("""
            SELECT status, COUNT(*) AS total
            FROM opportunities
            GROUP BY status
        """)

        if not pipeline.empty:
            fig = px.bar(
                pipeline,
                x="status",
                y="total",
                title="Opportunities by Status"
            )
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No opportunities available.")

    st.divider()

    st.subheader("Upcoming and Overdue Follow-ups")

    followups = get_followups()

    if followups:
        st.dataframe(
            pd.DataFrame(followups),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("No overdue follow-ups.")


# ============================================================
# EXECUTIVES
# ============================================================

elif page == "Executives":

    st.title("Executive Profiles")
    st.caption("Build and manage your executive talent intelligence database.")

    organizations = get_all_organizations()

    organization_options = {
        item["organization_name"]: item["organization_id"]
        for item in organizations
    }

    with st.expander("➕ Add New Executive", expanded=False):

        with st.form("add_executive_form"):

            full_name = st.text_input("Full Name")
            current_title = st.text_input("Current Job Title")

            organization_name = st.selectbox(
                "Organization",
                ["Not specified"] + list(organization_options.keys())
            )

            location = st.text_input("Location")

            years_experience = st.number_input(
                "Years of Experience",
                min_value=0,
                max_value=70,
                value=0
            )

            professional_summary = st.text_area(
                "Professional Summary"
            )

            linkedin_url = st.text_input("LinkedIn URL")

            submitted = st.form_submit_button("Save Executive")

            if submitted:

                if not full_name.strip():
                    st.error("Executive name is required.")

                else:
                    organization_id = organization_options.get(
                        organization_name
                    )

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
                        current_title,
                        organization_id,
                        location,
                        years_experience,
                        professional_summary,
                        linkedin_url
                    ))

                    st.success("Executive profile saved.")
                    st.rerun()

    st.divider()

    search = st.text_input("Search executives")

    executives = get_all_executives()

    if search:
        executives = [
            item for item in executives
            if search.lower() in str(item).lower()
        ]

    if executives:
        st.dataframe(
            pd.DataFrame(executives),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No executive profiles found.")


# ============================================================
# ORGANIZATIONS
# ============================================================

elif page == "Organizations":

    st.title("Organization Intelligence")
    st.caption("Manage organizations connected to your executive network.")

    with st.expander("➕ Add Organization"):

        with st.form("add_organization_form"):

            organization_name = st.text_input("Organization Name")
            industry = st.text_input("Industry")
            headquarters = st.text_input("Headquarters")
            website = st.text_input("Website")

            submitted = st.form_submit_button("Save Organization")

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
                        industry,
                        headquarters,
                        website
                    ))

                    st.success("Organization added.")
                    st.rerun()

    st.divider()

    organizations = get_all_organizations()

    if organizations:
        st.dataframe(
            pd.DataFrame(organizations),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No organizations added yet.")


# ============================================================
# INTERACTIONS
# ============================================================

elif page == "Interactions":

    st.title("Executive Interaction Tracking")
    st.caption("Record conversations, meetings, and follow-up commitments.")

    executives = get_all_executives()

    if not executives:
        st.warning("Add an executive profile first.")

    else:

        executive_options = {
            f"{item['full_name']} — {item['current_title'] or 'No title'}":
            item["executive_id"]
            for item in executives
        }

        with st.form("add_interaction_form"):

            selected_executive = st.selectbox(
                "Executive",
                list(executive_options.keys())
            )

            interaction_type = st.selectbox(
                "Interaction Type",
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
                "Interaction Date"
            )

            notes = st.text_area("Interaction Notes")

            has_followup = st.checkbox(
                "Schedule a follow-up"
            )

            followup_date = None

            if has_followup:
                followup_date = st.date_input(
                    "Follow-up Date"
                )

            submitted = st.form_submit_button("Save Interaction")

            if submitted:

                if not notes.strip():
                    st.error("Interaction notes are required.")

                elif has_followup and followup_date < interaction_date:
                    st.error(
                        "Follow-up date cannot be earlier than interaction date."
                    )

                else:

                    executive_id = executive_options[selected_executive]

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
                        str(interaction_date),
                        notes,
                        str(followup_date) if followup_date else None
                    ))

                    refresh_relationship(executive_id)

                    st.success("Interaction recorded and relationship score refreshed.")
                    st.rerun()

    st.divider()

    st.subheader("Interaction History")

    interaction_history = dataframe_query("""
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

    if not interaction_history.empty:
        st.dataframe(
            interaction_history,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No interactions recorded yet.")


# ============================================================
# RELATIONSHIPS
# ============================================================

elif page == "Relationships":

    st.title("Relationship Intelligence")
    st.caption("Measure interaction history and relationship activity.")

    executives = get_all_executives()

    if executives:

        executive_options = {
            f"{item['full_name']} — {item['current_title'] or 'No title'}":
            item["executive_id"]
            for item in executives
        }

        with st.form("refresh_relationship_form"):

            selected_executive = st.selectbox(
                "Select Executive",
                list(executive_options.keys())
            )

            submitted = st.form_submit_button(
                "Calculate Relationship Strength"
            )

            if submitted:

                executive_id = executive_options[selected_executive]

                score, status = refresh_relationship(executive_id)

                st.success(
                    f"Relationship score: {score}/100 | Status: {status}"
                )

                st.rerun()

    st.divider()

    relationships = get_all_relationships()

    if relationships:

        relationship_df = pd.DataFrame(relationships)

        st.dataframe(
            relationship_df,
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            relationship_df,
            x="full_name",
            y="relationship_strength",
            color="relationship_status",
            title="Executive Relationship Strength",
            range_y=[0, 100]
        )

        fig.update_layout(template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No relationship records yet. Add interactions and calculate scores.")

    st.caption(
        "Relationship scores are heuristic indicators based on recorded "
        "interactions and recency. They do not measure an executive's "
        "interest in changing jobs or willingness to accept an opportunity."
    )


# ============================================================
# OPPORTUNITIES
# ============================================================

elif page == "Opportunities":

    st.title("Leadership Opportunities")
    st.caption("Manage executive search assignments and candidate matching.")

    organizations = get_all_organizations()

    organization_options = {
        item["organization_name"]: item["organization_id"]
        for item in organizations
    }

    with st.expander("➕ Create Leadership Opportunity"):

        with st.form("add_opportunity_form"):

            role_title = st.text_input("Role Title")

            organization_name = st.selectbox(
                "Hiring Organization",
                ["Not specified"] + list(organization_options.keys())
            )

            industry = st.text_input("Industry")
            seniority_level = st.selectbox(
                "Seniority Level",
                [
                    "Manager",
                    "Director",
                    "Vice President",
                    "C-Suite",
                    "Board",
                    "Other"
                ]
            )

            role_description = st.text_area("Role Description")

            submitted = st.form_submit_button("Create Opportunity")

            if submitted:

                if not role_title.strip():
                    st.error("Role title is required.")

                else:

                    organization_id = organization_options.get(
                        organization_name
                    )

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
                        organization_id,
                        industry,
                        seniority_level,
                        role_description
                    ))

                    st.success("Leadership opportunity created.")
                    st.rerun()

    st.divider()

    opportunities = get_all_opportunities()

    if opportunities:

        opportunity_options = {
            f"{item['role_title']} — ID {item['opportunity_id']}":
            item
            for item in opportunities
        }

        selected_opportunity_name = st.selectbox(
            "Select Opportunity to Manage",
            list(opportunity_options.keys())
        )

        selected_opportunity = opportunity_options[
            selected_opportunity_name
        ]

        st.subheader("Opportunity Details")

        st.write(
            f"**Organization:** "
            f"{selected_opportunity['organization_name'] or 'Not specified'}"
        )

        st.write(
            f"**Industry:** "
            f"{selected_opportunity['industry'] or 'Not specified'}"
        )

        st.write(
            f"**Seniority:** "
            f"{selected_opportunity['seniority_level'] or 'Not specified'}"
        )

        st.write(
            f"**Status:** {selected_opportunity['status']}"
        )

        with st.form("update_opportunity_status_form"):

            new_status = st.selectbox(
                "Change Opportunity Status",
                ["Open", "On Hold", "Closed"],
                index=[
                    "Open", "On Hold", "Closed"
                ].index(selected_opportunity["status"])
                if selected_opportunity["status"] in [
                    "Open", "On Hold", "Closed"
                ] else 0
            )

            update_status = st.form_submit_button("Update Status")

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

        st.subheader("Match an Executive")

        executives = get_all_executives()

        if executives:

            executive_options = {
                f"{item['full_name']} — {item['current_title'] or 'No title'}":
                item["executive_id"]
                for item in executives
            }

            with st.form("match_executive_form"):

                selected_executive_name = st.selectbox(
                    "Select Executive",
                    list(executive_options.keys())
                )

                match_score = st.slider(
                    "Researcher-Assessed Match Score",
                    min_value=0,
                    max_value=100,
                    value=50
                )

                match_status = st.selectbox(
                    "Match Status",
                    [
                        "Under Review",
                        "Potential Match",
                        "Shortlisted",
                        "Not Suitable"
                    ]
                )

                match_submitted = st.form_submit_button(
                    "Save Candidate Match"
                )

                if match_submitted:

                    executive_id = executive_options[
                        selected_executive_name
                    ]

                    execute_query("""
                        INSERT INTO executive_opportunities (
                            executive_id,
                            opportunity_id,
                            match_score,
                            match_status
                        )
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(executive_id, opportunity_id)
                        DO UPDATE SET
                            match_score = excluded.match_score,
                            match_status = excluded.match_status
                    """, (
                        executive_id,
                        selected_opportunity["opportunity_id"],
                        match_score,
                        match_status
                    ))

                    st.success("Candidate match saved.")
                    st.rerun()

        else:
            st.info("Add executive profiles before matching candidates.")

        st.divider()

        st.subheader("Opportunity Candidate Pipeline")

        candidates = dataframe_query("""
            SELECT
                e.full_name,
                e.current_title,
                o.organization_name,
                eo.match_score,
                eo.match_status
            FROM executive_opportunities eo
            JOIN executives e
                ON eo.executive_id = e.executive_id
            LEFT JOIN organizations o
                ON e.organization_id = o.organization_id
            WHERE eo.opportunity_id = ?
            ORDER BY eo.match_score DESC
        """, (selected_opportunity["opportunity_id"],))

        if not candidates.empty:
            st.dataframe(
                candidates,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No candidate matches recorded for this opportunity.")

    else:
        st.info("Create a leadership opportunity to get started.")


# ============================================================
# AI RESEARCH ASSISTANT
# ============================================================

elif page == "AI Research Assistant":

    st.title("AI Executive Research Assistant")

    st.caption(
        "Evidence-based executive intelligence and leadership opportunity analysis."
    )

    try:
        from ai_research import (
            generate_executive_report,
            generate_research_questions
        )

        executives = get_all_executives()
        opportunities = get_all_opportunities()

        if not executives:

            st.warning(
                "No executive profiles available. "
                "Create an executive profile first."
            )

        else:

            executive_options = {
                f"{item['full_name']} — {item['current_title'] or 'No title'}":
                item
                for item in executives
            }

            selected_name = st.selectbox(
                "Select Executive",
                list(executive_options.keys())
            )

            selected_executive = executive_options[selected_name]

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
                "Compare Against Leadership Opportunity",
                list(opportunity_options.keys())
            )

            selected_opportunity = opportunity_options[
                selected_opportunity_name
            ]

            st.divider()

            st.subheader("Executive Profile")

            col1, col2 = st.columns(2)

            with col1:
                st.write(
                    f"**Name:** {selected_executive['full_name']}"
                )
                st.write(
                    f"**Title:** "
                    f"{selected_executive['current_title'] or 'Not provided'}"
                )
                st.write(
                    f"**Organization:** "
                    f"{selected_executive['organization_name'] or 'Not provided'}"
                )
                st.write(
                    f"**Industry:** "
                    f"{selected_executive['industry'] or 'Not provided'}"
                )

            with col2:
                st.write(
                    f"**Experience:** "
                    f"{selected_executive['years_experience'] or 'Not provided'}"
                )
                st.write(
                    f"**Location:** "
                    f"{selected_executive['location'] or 'Not provided'}"
                )
                st.write(
                    f"**LinkedIn:** "
                    f"{selected_executive['linkedin_url'] or 'Not provided'}"
                )

            st.write("**Professional Summary**")

            st.write(
                selected_executive["professional_summary"]
                or "No professional summary provided."
            )

            profile = {
                "Name": selected_executive["full_name"],
                "Current Title": selected_executive["current_title"],
                "Organization": selected_executive["organization_name"],
                "Industry": selected_executive["industry"],
                "Years of Experience": selected_executive["years_experience"],
                "Location": selected_executive["location"],
                "Professional Summary": selected_executive[
                    "professional_summary"
                ],
                "LinkedIn URL": selected_executive["linkedin_url"]
            }

            opportunity_description = None

            if selected_opportunity:

                opportunity_description = {
                    "Role": selected_opportunity["role_title"],
                    "Organization": selected_opportunity["organization_name"],
                    "Industry": selected_opportunity["industry"],
                    "Seniority": selected_opportunity["seniority_level"],
                    "Description": selected_opportunity["role_description"]
                }

            st.divider()

            st.subheader("Generate Research")

            report_col, questions_col = st.columns(2)

            with report_col:

                if st.button(
                    "Generate Executive Intelligence Report",
                    use_container_width=True
                ):

                    try:

                        with st.spinner(
                            "Analyzing executive information..."
                        ):

                            report = generate_executive_report(
                                profile,
                                opportunity_description
                            )

                        st.session_state["executive_report"] = report

                    except Exception as error:
                        st.error(f"Report generation failed: {error}")

            with questions_col:

                if st.button(
                    "Generate Research Questions",
                    use_container_width=True
                ):

                    try:

                        with st.spinner(
                            "Preparing research questions..."
                        ):

                            questions = generate_research_questions(
                                profile
                            )

                        st.session_state["research_questions"] = questions

                    except Exception as error:
                        st.error(f"Question generation failed: {error}")

            if "executive_report" in st.session_state:

                st.divider()
                st.subheader("Executive Intelligence Report")

                st.markdown(
                    st.session_state["executive_report"]
                )

                st.download_button(
                    "Download Executive Report",
                    data=st.session_state["executive_report"],
                    file_name="executive_intelligence_report.txt",
                    mime="text/plain"
                )

            if "research_questions" in st.session_state:

                st.divider()
                st.subheader("Recommended Research Questions")

                st.markdown(
                    st.session_state["research_questions"]
                )

                st.download_button(
                    "Download Research Questions",
                    data=st.session_state["research_questions"],
                    file_name="executive_research_questions.txt",
                    mime="text/plain"
                )

            st.caption(
                "AI-generated analysis is research assistance, not a verified "
                "background check or final hiring decision. Verify claims "
                "against reliable sources before relying on them."
            )

    except ImportError:
        st.error(
            "The AI research module or OpenAI package is unavailable. "
            "Check ai_research.py and requirements.txt."
        )

    except Exception as error:
        st.error(f"AI Research Assistant error: {error}")


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Executive Relationship Intelligence CRM | "
    "Research • Relationships • Leadership Opportunities"
)
