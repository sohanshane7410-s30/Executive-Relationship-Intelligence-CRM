
"""
Executive Research Assistant
----------------------------
Free, rules-based research report generator.

This module does NOT call an external AI API.
It uses only the information already stored in the CRM.

Outputs are research templates, not AI-generated conclusions
or independently verified background information.
"""

import re


def get_value(data, *keys):
    """Return the first non-empty value from a dictionary."""
    if not isinstance(data, dict):
        return None

    for key in keys:
        value = data.get(key)

        if value is not None and str(value).strip():
            return value

    return None


def display(value):
    """Convert a value into readable text."""
    if value is None:
        return "Not provided"

    if isinstance(value, (list, tuple)):
        return ", ".join(str(item) for item in value)

    if isinstance(value, dict):
        return "; ".join(
            f"{key}: {item}" for key, item in value.items()
        )

    result = str(value).strip()

    return result if result else "Not provided"


def extract_keywords(text):
    """Extract basic keywords for a transparent text comparison."""
    stop_words = {
        "about", "above", "after", "again", "against",
        "also", "among", "been", "being", "below",
        "between", "both", "could", "from", "have",
        "into", "more", "most", "only", "other",
        "over", "same", "some", "such", "than",
        "that", "their", "them", "then", "there",
        "these", "they", "this", "those", "through",
        "under", "until", "very", "were", "what",
        "when", "where", "which", "while", "with",
        "would", "your", "will", "work", "role",
        "lead", "leading", "leader", "executive",
        "responsible", "responsibilities"
    }

    words = re.findall(
        r"\b[a-zA-Z][a-zA-Z0-9+#.-]{3,}\b",
        str(text).lower()
    )

    return {
        word for word in words
        if word not in stop_words
    }


def generate_executive_report(
    executive_profile,
    opportunity_description=None
):
    """
    Generate a free, rules-based executive research report.

    Maintains the original function signature used by app.py.
    """

    if not isinstance(executive_profile, dict) or not executive_profile:
        raise ValueError(
            "A valid executive profile is required."
        )

    profile = executive_profile
    opportunity = opportunity_description or {}

    name = display(
        get_value(profile, "full_name", "name", "executive_name")
    )

    title = display(
        get_value(profile, "current_title", "title")
    )

    organization = display(
        get_value(profile, "organization", "organization_name")
    )

    industry = display(
        get_value(profile, "industry")
    )

    location = display(
        get_value(profile, "location")
    )

    experience = display(
        get_value(profile, "years_experience", "experience")
    )

    summary = display(
        get_value(profile, "professional_summary", "summary")
    )

    linkedin = display(
        get_value(profile, "linkedin_url", "linkedin")
    )

    report = []

    report.append("# EXECUTIVE INTELLIGENCE RESEARCH REPORT")

    report.append(
        "> Generation method: Free, rules-based research template. "
        "No external AI API was used."
    )

    report.append(
        "> Evidence standard: CRM-entered information only. "
        "No independent verification has been performed."
    )

    report.append("\n---\n")

    # --------------------------------------------------------
    # 1. EXECUTIVE OVERVIEW
    # --------------------------------------------------------

    report.append("## 1. EXECUTIVE OVERVIEW")

    report.append(f"- **Executive:** {name}")
    report.append(f"- **Current title:** {title}")
    report.append(f"- **Organization:** {organization}")
    report.append(f"- **Industry:** {industry}")
    report.append(f"- **Location:** {location}")
    report.append(f"- **Years of experience:** {experience}")

    report.append("\n### Professional summary supplied in the CRM")

    if summary != "Not provided":
        report.append(summary)
    else:
        report.append(
            "No professional summary has been recorded. "
            "Additional research is required."
        )

    report.append("\n---\n")

    # --------------------------------------------------------
    # 2. DOCUMENTED INFORMATION
    # --------------------------------------------------------

    report.append("## 2. DOCUMENTED PROFILE FIELDS")

    report.append(
        "The following information is present in the CRM record. "
        "Its presence does not establish independent verification."
    )

    fields = [
        ("Name", name),
        ("Current title", title),
        ("Organization", organization),
        ("Industry", industry),
        ("Location", location),
        ("Years of experience", experience),
        ("Professional summary", summary),
        ("LinkedIn URL", linkedin)
    ]

    for label, value in fields:
        status = (
            "Provided"
            if value != "Not provided"
            else "Missing"
        )

        report.append(f"- **{label}:** {status}")

    report.append("\n---\n")

    # --------------------------------------------------------
    # 3. LEADERSHIP EXPERIENCE
    # --------------------------------------------------------

    report.append("## 3. LEADERSHIP EXPERIENCE")

    if summary != "Not provided":
        report.append(
            "The professional summary contains the following "
            "user-entered information:"
        )
        report.append(f"\n> {summary}")

        report.append(
            "\nTreat these statements as claims requiring verification. "
            "The CRM does not currently contain independent evidence "
            "of the executive's leadership scope."
        )
    else:
        report.append(
            "The CRM does not contain sufficient information to "
            "evaluate leadership experience."
        )

    report.append("\n### Leadership evidence to collect")

    report.append(
        "- Number of direct and indirect reports."
    )
    report.append(
        "- Organizational and geographical scope."
    )
    report.append(
        "- Budget or operational responsibility."
    )
    report.append(
        "- Strategic initiatives personally led."
    )
    report.append(
        "- Documented outcomes and measurable impact."
    )

    report.append("\n---\n")

    # --------------------------------------------------------
    # 4. ACHIEVEMENTS AND MEASURABLE IMPACT
    # --------------------------------------------------------

    report.append("## 4. ACHIEVEMENTS AND MEASURABLE IMPACT")

    report.append(
        "No independently verified achievement metrics are available "
        "from the supplied CRM fields."
    )

    report.append("\nResearcher should investigate:")

    report.append(
        "1. Specific strategic initiatives led by the executive."
    )
    report.append(
        "2. Baseline performance before each initiative."
    )
    report.append(
        "3. Measured results after implementation."
    )
    report.append(
        "4. The executive's individual contribution."
    )
    report.append(
        "5. Independent sources that substantiate the results."
    )

    report.append("\n---\n")

    # --------------------------------------------------------
    # 5. OPPORTUNITY COMPARISON
    # --------------------------------------------------------

    report.append("## 5. LEADERSHIP OPPORTUNITY COMPARISON")

    if isinstance(opportunity, dict) and opportunity:

        role = display(
            get_value(opportunity, "role_title", "title")
        )

        client = display(
            get_value(
                opportunity,
                "organization_name",
                "organization"
            )
        )

        opportunity_industry = display(
            get_value(opportunity, "industry")
        )

        seniority = display(
            get_value(opportunity, "seniority_level")
        )

        description = display(
            get_value(
                opportunity,
                "role_description",
                "description"
            )
        )

        report.append(f"- **Opportunity:** {role}")
        report.append(f"- **Client organization:** {client}")
        report.append(f"- **Industry:** {opportunity_industry}")
        report.append(f"- **Seniority:** {seniority}")
        report.append(f"- **Role description:** {description}")

        profile_text = " ".join([
            str(title),
            str(industry),
            str(summary)
        ])

        opportunity_text = " ".join([
            str(role),
            str(opportunity_industry),
            str(description),
            str(seniority)
        ])

        shared_terms = (
            extract_keywords(profile_text)
            & extract_keywords(opportunity_text)
        )

        report.append("\n### Preliminary keyword comparison")

        if shared_terms:
            report.append(
                "**Terms appearing in both supplied records:** "
                + ", ".join(sorted(shared_terms))
            )
        else:
            report.append(
                "No obvious shared keywords were identified "
                "by the basic text comparison."
            )

        report.append(
            "\nThis is a simple text comparison, not an assessment "
            "of candidate suitability. Shared keywords do not prove "
            "competence or experience."
        )

        report.append("\n### Human research priorities")

        report.append(
            "- Verify the executive's actual experience against "
            "the role requirements."
        )
        report.append(
            "- Establish the scale of comparable responsibilities."
        )
        report.append(
            "- Collect evidence of measurable results."
        )
        report.append(
            "- Investigate any important experience gaps."
        )

    else:
        report.append(
            "No specific leadership opportunity was selected. "
            "Opportunity comparison was not performed."
        )

    report.append("\n---\n")

    # --------------------------------------------------------
    # 6. INFORMATION GAPS
    # --------------------------------------------------------

    report.append("## 6. INFORMATION GAPS")

    missing_fields = []

    if title == "Not provided":
        missing_fields.append("Current professional title")

    if organization == "Not provided":
        missing_fields.append("Current organization")

    if industry == "Not provided":
        missing_fields.append("Industry experience")

    if location == "Not provided":
        missing_fields.append("Professional location")

    if experience == "Not provided":
        missing_fields.append("Total years of experience")

    if summary == "Not provided":
        missing_fields.append("Professional and leadership summary")

    if linkedin == "Not provided":
        missing_fields.append("LinkedIn profile or another professional source")

    if missing_fields:
        for field in missing_fields:
            report.append(f"- {field}")
    else:
        report.append(
            "All basic profile fields are populated. "
            "However, external verification is still required."
        )

    report.append("\n### Additional evidence gaps")

    report.append(
        "- Complete career chronology and employment dates."
    )
    report.append(
        "- Leadership scope and organizational scale."
    )
    report.append(
        "- Quantified achievements and business impact."
    )
    report.append(
        "- Independent references and source documentation."
    )
    report.append(
        "- Evidence of specialist or technical expertise."
    )

    report.append("\n---\n")

    # --------------------------------------------------------
    # 7. RECOMMENDED RESEARCH PLAN
    # --------------------------------------------------------

    report.append("## 7. RECOMMENDED RESEARCH PLAN")

    report.append(
        "1. Establish and verify the executive's employment history."
    )
    report.append(
        "2. Investigate major leadership roles and responsibilities."
    )
    report.append(
        "3. Identify strategic achievements and measurable outcomes."
    )
    report.append(
        "4. Verify important claims using reliable external sources."
    )
    report.append(
        "5. Compare verified evidence against the opportunity requirements."
    )
    report.append(
        "6. Record source links, publication dates, and verification status."
    )

    report.append("\n---\n")

    # --------------------------------------------------------
    # 8. OVERALL RESEARCH ASSESSMENT
    # --------------------------------------------------------

    report.append("## 8. OVERALL RESEARCH ASSESSMENT")

    report.append(
        "This report organizes the information currently available "
        "in the CRM and identifies areas requiring further investigation."
    )

    report.append(
        "\nThe supplied record is not sufficient on its own to establish "
        "leadership effectiveness, validate achievements, or determine "
        "suitability for a leadership opportunity."
    )

    report.append(
        "\nNo hiring recommendation or inference about the executive's "
        "willingness to change jobs has been made."
    )

    report.append("\n---\n")

    report.append("**REPORT STATUS: TEMPLATE-GENERATED / REQUIRES VERIFICATION**")

    return "\n".join(report)


def generate_research_questions(executive_profile):
    """
    Generate ten structured research questions without using an API.

    Maintains the original function signature used by app.py.
    """

    if not isinstance(executive_profile, dict) or not executive_profile:
        raise ValueError(
            "A valid executive profile is required."
        )

    name = display(
        get_value(
            executive_profile,
            "full_name",
            "name",
            "executive_name"
        )
    )

    title = display(
        get_value(
            executive_profile,
            "current_title",
            "title"
        )
    )

    organization = display(
        get_value(
            executive_profile,
            "organization",
            "organization_name"
        )
    )

    summary = display(
        get_value(
            executive_profile,
            "professional_summary",
            "summary"
        )
    )

    questions = [
        (
            f"What reliable sources confirm {name}'s current role "
            f"as {title} at {organization}?"
        ),
        (
            "What is the executive's complete career chronology, "
            "including employer names, job titles, and dates?"
        ),
        (
            "What teams, budgets, business units, or geographical "
            "areas has the executive directly or indirectly managed?"
        ),
        (
            "Which major strategic initiatives did the executive "
            "personally lead, and what was their specific responsibility?"
        ),
        (
            "What measurable results followed those initiatives? "
            "Can the baseline, time period, and outcome be verified?"
        ),
        (
            "Which claims in the professional summary can be supported "
            "by independent documents, reliable reporting, or references? "
            f"Summary supplied: {summary}"
        ),
        (
            "What specialist, technical, or industry expertise has "
            "the executive demonstrated through specific projects "
            "or documented achievements?"
        ),
        (
            "What important strategic decisions has the executive made, "
            "and what evidence demonstrates the impact of those decisions?"
        ),
        (
            "Which credible independent sources can verify the executive's "
            "career history, leadership scope, and business achievements?"
        ),
        (
            "What critical information remains missing, contradictory, "
            "or unverified, and what should be investigated next?"
        )
    ]

    output = [
        "# EXECUTIVE RESEARCH QUESTIONS",
        "",
        f"**Executive:** {name}",
        f"**Current title:** {title}",
        f"**Organization:** {organization}",
        "",
        "> Generation method: Free, rules-based question template.",
        "> These questions are not generated by an external AI model.",
        "",
        "---",
        ""
    ]

    for number, question in enumerate(questions, start=1):
        output.append(f"{number}. {question}")
        output.append("")

    output.extend([
        "---",
        "",
        "**RESEARCH STANDARD:** Record evidence, source links, "
        "dates, and verification status for every material claim.",
        "",
        "**STATUS:** RESEARCH QUESTIONS GENERATED / VERIFICATION REQUIRED"
    ])

    return "\n".join(output)
