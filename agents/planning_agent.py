# agents/planning_agent.py

from datetime import datetime


def generate_project_plan(
    project_name,
    deadline,
    team_size,
    provider=None
):
    """
    Offline AI Planner Agent
    Generates a project roadmap without external AI APIs.
    """

    try:
        team_size = int(team_size)
    except:
        team_size = 5

    plan = f"""
==================================================
SMART TEAM WORK OS - AI PROJECT PLANNER
==================================================

Project Name : {project_name}
Deadline     : {deadline}
Team Size    : {team_size}

==================================================
PROJECT ROADMAP
==================================================

PHASE 1 - REQUIREMENT ANALYSIS
--------------------------------
• Gather project requirements
• Define project scope
• Identify stakeholders
• Prepare documentation

Estimated Duration: 10%

==================================================

PHASE 2 - SYSTEM DESIGN
--------------------------------
• Design architecture
• Database schema design
• UI/UX wireframes
• Technology selection

Estimated Duration: 15%

==================================================

PHASE 3 - DEVELOPMENT
--------------------------------
• Backend development
• Frontend development
• API integration
• Authentication system

Estimated Duration: 40%

==================================================

PHASE 4 - TESTING
--------------------------------
• Unit Testing
• Integration Testing
• Bug Fixing
• Performance Testing

Estimated Duration: 20%

==================================================

PHASE 5 - DEPLOYMENT
--------------------------------
• Production Deployment
• Monitoring Setup
• Documentation
• User Training

Estimated Duration: 15%

==================================================
TEAM RECOMMENDATION
==================================================

Project Manager      : 1
Backend Developers   : {max(1, team_size // 3)}
Frontend Developers  : {max(1, team_size // 3)}
QA/Test Engineers    : {max(1, team_size // 4)}

==================================================
RISK ANALYSIS
==================================================

Risk Level : Medium

Potential Risks:
• Delayed requirements
• Resource availability
• Testing delays
• Scope creep

Mitigation:
• Weekly progress reviews
• Sprint planning
• Task tracking
• Automated testing

==================================================
SUCCESS METRICS
==================================================

✔ On-time delivery
✔ 95% bug-free release
✔ Team collaboration
✔ Client satisfaction

Generated At:
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

==================================================
"""

    return plan