
import os
from openai import OpenAI


def generate_executive_report(
    executive_profile,
    opportunity_description=None
):
    """
    Generate a structured executive intelligence report.
    Uses only the supplied information.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is not configured."
        )

    client = OpenAI(api_key=api_key)

    prompt = f"""
You are an executive research intelligence assistant.

Analyze the supplied executive information.

EXECUTIVE PROFILE:
{executive_profile}

LEADERSHIP OPPORTUNITY:
{opportunity_description or "No specific opportunity supplied."}

Produce a structured report with these sections:

1. Executive Overview
2. Documented Leadership Experience
3. Measurable Achievements
4. Relevant Expertise
5. Potential Opportunity Alignment
6. Information Gaps
7. Recommended Research Questions
8. Overall Research Assessment

IMPORTANT RULES:

- Never invent achievements, qualifications or employment history.
- Distinguish verified facts from unverified claims.
- Identify missing information explicitly.
- Do not infer willingness to change jobs.
- Do not make unsupported claims about personality.
- Do not use protected personal characteristics.
- Explain the evidence behind every assessment.
- Treat the output as research assistance, not a final hiring decision.
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )

    return response.output_text

