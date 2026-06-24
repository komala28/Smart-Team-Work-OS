from .llm_client import call_llm


def team_assistant(question, provider=None):

    prompt = f"""
You are an AI Team Assistant.

Help employees with:
- Project planning
- Task management
- Productivity
- Software development
- Team collaboration

User Question:
{question}
"""

    return call_llm(
        prompt,
        provider=provider,
        temperature=0.6,
        max_tokens=700
    )


def summarize_project_collaboration(
    project_name,
    plan,
    assignment,
    risk,
    productivity,
    provider=None
):

    prompt = f"""
You are an AI collaboration specialist.

Project:
{project_name}

Project Plan:
{plan}

Task Assignment:
{assignment}

Risk Analysis:
{risk}

Productivity Recommendations:
{productivity}

Provide:
1. A concise executive summary.
2. Key risks and mitigation.
3. Recommended next steps.
4. Team coordination advice.
"""

    return call_llm(
        prompt,
        provider=provider,
        temperature=0.6,
        max_tokens=800
    )