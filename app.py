
import streamlit as st
import pandas as pd
import plotly.express as px

from database import initialize_database
from executives import add_executive, get_all_executives, search_executives
from organizations import add_organization, get_all_organizations
from interactions import (
    add_interaction,
    get_executive_interactions,
    get_upcoming_followups,
    get_interaction_count
)
from relationships import get_all_relationships
from opportunities import (
    add_opportunity,
    get_all_opportunities,
    match_executive_to_opportunity,
    get_opportunity_candidates
)


st.set_page_config(
    page_title="Executive Intelligence CRM",
    page_icon="🏛️",
    layout="wide"
)

initialize_database()

st.markdown("""
<style>
.stApp {
    background: #080D19;
    color: #F1F5F9;
}
[data-testid="stSidebar"] {
    background: #101827;
}
[data-testid="stMetric"] {
    background: #131F33;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #26354D;
}
h1, h2, h3 {
    color: #E2E8F0;
}
</style>
""", unsafe_allow_html=True)


st.sidebar.title("🏛️ Executive Intelligence")
st.sidebar.caption("Relationship Management Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Executives",
        "Organizations",
        "Interactions",
        "Relationships",
        "Opportunities"
    ]
)


# DASHBOARD
if page == "Dashboard":

    st.title("Executive Intelligence Dashboard")
    st.caption("Executive relationships, leadership pipelines and research intelligence")

    executives = get_all_executives()
    organizations = get_all_organizations()
    opportunities = get_all_opportunities()
    followups = get_upcoming_followups()
    relationships = get_all_relationships()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Executives", len(executives))
    c2.metric("Organizations", len(organizations))
    c3.metric("Opportunities", len(opportunities))
    c4.metric("Interactions", get_interaction_count())

    st.divider()

    st.subheader("Relationship Intelligence")

    if relationships:
        relationship_df = pd.DataFrame(relationships)

        fig = px.bar(
            relationship_df,
            x="full_name",
            y="relationship_strength",
            color="relationship_status",
            title="Executive Relationship Strength",
            range_y=[0, 100]
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No relationship records available yet.")

    st.subheader("Upcoming Follow-ups")

    if followups:
        st.dataframe(
            pd.DataFrame(followups),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No upcoming follow-ups recorded.")


# EXECUTIVES
elif page == "Executives":

    st.title("Executive Database")

    with st.expander("Register New Executive"):

        organizations = get_all_organizations()

        org_options = {
            org["organization_name"]: org["organization_id"]
            for org in organizations
        }

        with st.form("executive_form"):

            name = st.text_input("Full Name")
            title = st.text_input("Current Job Title")

            organization = st.selectbox(
                "Organization",
                ["Not specified"] + list(org_options.keys())
            )

            location = st.text_input("Location")
            experience = st.number_input(
                "Years of Experience",
                min_value=0,
                max_value=70,
                value=0
            )

            summary = st.text_area("Professional Summary")
            linkedin = st.text_input("LinkedIn URL")

            submitted = st.form_submit_button("Save Executive")

            if submitted:
                if not name.strip():
                    st.error("Full name is required.")
                else:
                    org_id = org_options.get(organization)

                    add_executive(
                        name,
                        title,
                        org_id,
                        location,
                        experience,
                        summary,
                        linkedin
                    )

                    st.success("Executive registered successfully!")
                    st.rerun()

    keyword = st.text_input("Search executives")

    results = (
        search_executives(keyword)
        if keyword.strip()
        else get_all_executives()
    )

    st.dataframe(
        pd.DataFrame(results),
        use_container_width=True,
        hide_index=True
    )


# ORGANIZATIONS
elif page == "Organizations":

    st.title("Organization Management")

    with st.form("organization_form"):

        name = st.text_input("Organization Name")
        industry = st.text_input("Industry")
        headquarters = st.text_input("Headquarters")
        website = st.text_input("Website")

        submitted = st.form_submit_button("Add Organization")

        if submitted:
            if not name.strip():
                st.error("Organization name is required.")
            else:
                add_organization(
                    name,
                    industry,
                    headquarters,
                    website
                )

                st.success("Organization added!")
                st.rerun()

    st.subheader("Registered Organizations")

    organizations = get_all_organizations()

    st.dataframe(
        pd.DataFrame(organizations),
        use_container_width=True,
        hide_index=True
    )


# INTERACTIONS
elif page == "Interactions":

    st.title("Interaction Tracking")

    executives = get_all_executives()

    if executives:

        executive_map = {
            f"{e['full_name']} — {e['current_title'] or 'No title'}":
            e["executive_id"]
            for e in executives
        }

        with st.form("interaction_form"):

            selected = st.selectbox(
                "Select Executive",
                list(executive_map.keys())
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

            notes = st.text_area("Conversation Notes")
            followup = st.date_input("Next Follow-up Date")

            submitted = st.form_submit_button("Save Interaction")

            if submitted:
                if not notes.strip():
                    st.error("Conversation notes are required.")
                else:
                    add_interaction(
                        executive_map[selected],
                        interaction_type,
                        notes,
                        next_followup_date=str(followup)
                    )

                    st.success("Interaction recorded!")
                    st.rerun()

        selected_executive = st.selectbox(
            "View interaction history",
            list(executive_map.keys()),
            key="history_executive"
        )

        history = get_executive_interactions(
            executive_map[selected_executive]
        )

        st.dataframe(
            pd.DataFrame(history),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Register an executive first.")


# RELATIONSHIPS
elif page == "Relationships":

    st.title("Relationship Intelligence")

    relationships = get_all_relationships()

    if relationships:

        df = pd.DataFrame(relationships)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No relationship records found.")


# OPPORTUNITIES
elif page == "Opportunities":

    st.title("Leadership Opportunities")

    organizations = get_all_organizations()

    org_options = {
        org["organization_name"]: org["organization_id"]
        for org in organizations
    }

    with st.form("opportunity_form"):

        role = st.text_input("Leadership Role")

        organization = st.selectbox(
            "Organization",
            ["Not specified"] + list(org_options.keys())
        )

        industry = st.text_input("Industry")
        seniority = st.selectbox(
            "Seniority",
            ["Executive", "Senior Executive", "C-Suite", "Board"]
        )

        description = st.text_area("Role Description")

        submitted = st.form_submit_button("Create Opportunity")

        if submitted:
            if not role.strip():
                st.error("Role title is required.")
            else:
                add_opportunity(
                    role,
                    org_options.get(organization),
                    industry,
                    seniority,
                    description
                )

                st.success("Opportunity created!")
                st.rerun()

    opportunities = get_all_opportunities()

    st.subheader("Open Leadership Opportunities")

    if opportunities:

        for opportunity in opportunities:

            with st.expander(
                f"{opportunity['role_title']} — {opportunity['status']}"
            ):

                st.write(opportunity["role_description"] or "No description")
                st.write("Industry:", opportunity["industry"])

                executives = get_all_executives()

                if executives:

                    candidate_options = {
                        e["full_name"]: e["executive_id"]
                        for e in executives
                    }

                    candidate = st.selectbox(
                        "Select Executive",
                        list(candidate_options.keys()),
                        key=f"candidate_{opportunity['opportunity_id']}"
                    )

                    score = st.slider(
                        "Researcher-assessed match score",
                        0,
                        100,
                        50,
                        key=f"score_{opportunity['opportunity_id']}"
                    )

                    if st.button(
                        "Save Candidate Match",
                        key=f"match_{opportunity['opportunity_id']}"
                    ):

                        match_executive_to_opportunity(
                            candidate_options[candidate],
                            opportunity["opportunity_id"],
                            score
                        )

                        st.success("Candidate match saved!")
                        st.rerun()

                candidates = get_opportunity_candidates(
                    opportunity["opportunity_id"]
                )

                if candidates:
                    st.write("Matched Candidates")
                    st.dataframe(
                        pd.DataFrame(candidates),
                        use_container_width=True,
                        hide_index=True
                    )

    else:
        st.info("No opportunities created yet.")

