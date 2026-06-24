from .llm_client import call_llm


def predict_risk(task, progress, deadline, provider=None):

    prompt = f"""
Analyze the risk for the following task.

Task:
{task}

Progress:
{progress}

Deadline:
{deadline}

Give:

1. Risk Level (Low/Medium/High)
2. Main Reasons
3. Suggestions to reduce risk
"""

    return call_llm(
        prompt,
        provider=provider,
        temperature=0.4,
        max_tokens=500
    )