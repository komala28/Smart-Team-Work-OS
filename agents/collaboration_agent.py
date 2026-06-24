from .planning_agent import generate_project_plan
from .assignment_agent import assign_tasks
from .risk_agent import predict_risk
from .productivity_agent import improve_productivity
from .assistant_agent import summarize_project_collaboration


def run_collaboration_chain(
    project_name,
    deadline,
    team_size,
    members,
    provider=None
):
    plan = generate_project_plan(
        project_name,
        deadline,
        team_size,
        provider=provider
    )

    assignment = assign_tasks(
        plan,
        members,
        provider=provider
    )

    risk = predict_risk(
        plan,
        provider=provider
    )

    productivity = improve_productivity(
        plan,
        provider=provider
    )

    summary = summarize_project_collaboration(
        project_name,
        plan,
        assignment,
        risk,
        productivity,
        provider=provider
    )

    return {
        "plan": plan,
        "assignment": assignment,
        "risk": risk,
        "productivity": productivity,
        "summary": summary,
    }
