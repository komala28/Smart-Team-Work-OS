from .llm_client import call_llm


def improve_productivity(plan_text, provider=None):
    prompt = f"""
You are an expert productivity coach for software teams.

Review the project plan below and provide:
1. Productivity enhancements
2. Prioritization advice
3. Collaboration best practices
4. Efficiency recommendations

Project Plan:
{plan_text}
"""

    return call_llm(
        prompt,
        provider=provider,
        temperature=0.6,
        max_tokens=700
    )
