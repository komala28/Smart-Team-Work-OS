from .llm_client import call_llm


def assign_tasks(tasks, members, provider=None):

    prompt = f"""
You are an AI Team Manager.

Assign tasks to the most suitable team members.

Tasks:
{tasks}

Team Members:
{members}

Provide:

1. Task Assignment
2. Reason for Assignment
3. Workload Balance Suggestions
"""

    return call_llm(
        prompt,
        provider=provider,
        temperature=0.5,
        max_tokens=700
    )