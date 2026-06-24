import os
from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from config import Config

from models import (
    db,
    User,
    Project,
    Task
)

# ==========================
# AI AGENTS
# ==========================

from agents.planning_agent import generate_project_plan
from agents.assignment_agent import assign_tasks
from agents.risk_agent import predict_risk
from agents.assistant_agent import team_assistant, summarize_project_collaboration
from agents.collaboration_agent import run_collaboration_chain
from agents.rag_agent import upload_document, answer_document_query

# ==========================
# APP
# ==========================

app = Flask(__name__)

load_dotenv()
app.config.from_object(Config)

db.init_app(app)

# ==========================
# LOGIN MANAGER
# ==========================

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ==========================
# HOME
# ==========================

@app.route("/")
def home():
    return render_template("home.html")


# ==========================
# REGISTER
# ==========================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]

        password = generate_password_hash(
            request.form["password"]
        )

        existing_user = User.query.filter_by(
            username=username
        ).first()

        if existing_user:
            flash("Username already exists")
            return redirect(url_for("register"))

        user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration Successful")

        return redirect(url_for("login"))

    return render_template("register.html")


# ==========================
# LOGIN
# ==========================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(
            username=username
        ).first()

        if user and check_password_hash(
            user.password,
            password
        ):
            login_user(user)

            return redirect(
                url_for("dashboard")
            )

        flash("Invalid Credentials")

    return render_template("login.html")


# ==========================
# DASHBOARD
# ==========================

@app.route("/dashboard")
@login_required
def dashboard():

    total_projects = Project.query.count()

    total_tasks = Task.query.count()

    completed_tasks = Task.query.filter_by(
        status="Completed"
    ).count()

    pending_tasks = Task.query.filter_by(
        status="Todo"
    ).count()

    return render_template(
        "dashboard.html",
        total_projects=total_projects,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        user=current_user
    )


# ==========================
# PROJECTS
# ==========================

@app.route("/projects")
@login_required
def projects():

    projects = Project.query.all()

    return render_template(
        "projects.html",
        projects=projects
    )


@app.route("/projects/create", methods=["GET", "POST"])
@login_required
def create_project():

    if request.method == "POST":

        project = Project(
            title=request.form["title"],
            description=request.form["description"],
            created_by=current_user.id
        )

        db.session.add(project)
        db.session.commit()

        flash("Project Created")

        return redirect(
            url_for("projects")
        )

    return render_template(
        "create_project.html"
    )


@app.route("/projects/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_project(id):

    project = Project.query.get_or_404(id)

    if request.method == "POST":

        project.title = request.form["title"]

        project.description = request.form["description"]

        project.status = request.form["status"]

        db.session.commit()

        flash("Project Updated")

        return redirect(
            url_for("projects")
        )

    return render_template(
        "edit_project.html",
        project=project
    )


@app.route("/projects/delete/<int:id>")
@login_required
def delete_project(id):

    project = Project.query.get_or_404(id)

    db.session.delete(project)

    db.session.commit()

    flash("Project Deleted")

    return redirect(
        url_for("projects")
    )


# ==========================
# TASKS
# ==========================

@app.route("/tasks")
@login_required
def tasks():

    tasks = Task.query.all()

    return render_template(
        "tasks.html",
        tasks=tasks
    )


@app.route("/tasks/create", methods=["GET", "POST"])
@login_required
def create_task():

    projects = Project.query.all()

    if request.method == "POST":

        task = Task(
            title=request.form["title"],
            description=request.form["description"],
            priority=request.form["priority"],
            assigned_to=request.form["assigned_to"],
            project_id=request.form["project_id"]
        )

        db.session.add(task)
        db.session.commit()

        flash("Task Created")

        return redirect(
            url_for("tasks")
        )

    return render_template(
        "create_task.html",
        projects=projects
    )


@app.route("/tasks/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_task(id):

    task = Task.query.get_or_404(id)

    projects = Project.query.all()

    if request.method == "POST":

        task.title = request.form["title"]

        task.description = request.form["description"]

        task.priority = request.form["priority"]

        task.status = request.form["status"]

        task.assigned_to = request.form["assigned_to"]

        task.project_id = request.form["project_id"]

        db.session.commit()

        flash("Task Updated")

        return redirect(
            url_for("tasks")
        )

    return render_template(
        "edit_task.html",
        task=task,
        projects=projects
    )


@app.route("/tasks/delete/<int:id>")
@login_required
def delete_task(id):

    task = Task.query.get_or_404(id)

    db.session.delete(task)

    db.session.commit()

    flash("Task Deleted")

    return redirect(
        url_for("tasks")
    )


# ==========================
# ANALYTICS
# ==========================

@app.route("/analytics")
@login_required
def analytics():

    total_projects = Project.query.count()

    total_tasks = Task.query.count()

    completed_tasks = Task.query.filter_by(
        status="Completed"
    ).count()

    pending_tasks = total_tasks - completed_tasks

    completion_rate = 0

    if total_tasks > 0:
        completion_rate = round(
            (completed_tasks / total_tasks) * 100,
            2
        )

    return render_template(
        "analytics.html",
        total_projects=total_projects,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        completion_rate=completion_rate
    )


# ==========================
# AI HOME
# ==========================

@app.route("/ai")
@login_required
def ai_home():
    return render_template("ai_home.html")


# ==========================
# AI PROJECT PLANNER
# ==========================

@app.route("/ai/planner", methods=["GET", "POST"])
@login_required
def ai_planner():

    result = None
    error = None
    warning = None
    provider_configured = False
    configured_providers = []
    configured_provider_codes = []

    selected_provider = None
    if request.method == "POST":
        selected_provider = request.form.get("provider")
        try:
            result = generate_project_plan(
                request.form["project_name"],
                request.form["deadline"],
                request.form["team_size"],
                provider=selected_provider
            )
        except RuntimeError as exc:
            error = str(exc)
        except Exception as exc:
            error = f"Error: {str(exc)}"
            app.logger.exception(exc)

    # Detect which providers are configured via environment for UI hints
    if os.getenv("OPENAI_API_KEY"):
        provider_configured = True
        configured_providers.append("OpenAI")
        configured_provider_codes.append("openai")
    if os.getenv("GOOGLE_API_KEY"):
        provider_configured = True
        configured_providers.append("Gemini")
        configured_provider_codes.append("gemini")
    if os.getenv("OLLAMA_URL"):
        provider_configured = True
        configured_providers.append("Ollama")
        configured_provider_codes.append("ollama")

    if selected_provider and configured_provider_codes and selected_provider not in configured_provider_codes:
        fallback = configured_provider_codes[0]
        warning = (
            f"Requested provider '{selected_provider}' is not configured. "
            f"Using '{fallback}' instead."
        )

    return render_template(
        "ai_planner.html",
        result=result,
        error=error,
        provider_configured=provider_configured,
        configured_providers=configured_providers,
        configured_provider_codes=configured_provider_codes
    )


# ==========================
# AI TASK ASSIGNMENT
# ==========================

@app.route("/ai/assignment", methods=["GET", "POST"])
@login_required
def ai_assignment():

    result = None

    if request.method == "POST":
        result = assign_tasks(
            request.form["tasks"],
            request.form["members"]
        )

    return render_template(
        "ai_assignment.html",
        result=result
    )


# ==========================
# AI RISK ANALYSIS
# ==========================

@app.route("/ai/risk", methods=["GET", "POST"])
@login_required
def ai_risk():

    result = None

    if request.method == "POST":
        result = predict_risk(
            request.form["task"],
            request.form["progress"],
            request.form["deadline"],
            provider=request.form.get("provider")
        )

    return render_template(
        "ai_risk.html",
        result=result
    )


# ==========================
# AI ASSISTANT
# ==========================

@app.route("/ai/assistant", methods=["GET", "POST"])
@login_required
def ai_assistant():

    result = None

    if request.method == "POST":
        result = team_assistant(
            request.form["question"],
            provider=request.form.get("provider")
        )

    return render_template(
        "ai_assistant.html",
        result=result
    )


# ==========================
# AI COLLABORATION CHAIN
# ==========================

@app.route("/ai/collaboration", methods=["GET", "POST"])
@login_required
def ai_collaboration():

    result = None

    if request.method == "POST":
        result = run_collaboration_chain(
            request.form["project_name"],
            request.form["deadline"],
            request.form["team_size"],
            request.form["members"],
            provider=request.form.get("provider")
        )

    return render_template(
        "ai_chain.html",
        result=result
    )


# ==========================
# AI DOCUMENTS / RAG
# ==========================

@app.route("/ai/rag", methods=["GET", "POST"])
@login_required
def ai_rag():

    upload_message = None

    if request.method == "POST":
        uploaded_file = request.files.get("document")
        try:
            upload_document(uploaded_file)
            upload_message = "Document uploaded successfully."
        except Exception as exc:
            upload_message = str(exc)

    return render_template(
        "ai_rag.html",
        upload_message=upload_message,
        result=None
    )


'''@app.route("/ai/rag/query", methods=["POST"])
@login_required
def ai_rag_query():

    query = request.form["query"]
    provider = request.form.get("provider")
    result = answer_document_query(query, provider=provider)

    return render_template(
        "ai_rag.html",
        upload_message=None,
        result=result
    )'''

@app.route("/ai/rag/query", methods=["POST"])
@login_required
def ai_rag_query():

    query = request.form["query"]
    provider = request.form.get("provider")

    try:
        result = answer_document_query(
            query,
            provider=provider
        )

    except Exception as e:

        result = (
            f"AI Service Error:\n\n{str(e)}\n\n"
            "If you are using Ollama:\n"
            "1. Run: ollama serve\n"
            "2. Run: ollama pull llama3\n"
            "3. Restart Flask"
        )

    return render_template(
        "ai_rag.html",
        upload_message=None,
        result=result
    )


# ==========================
# LOGOUT
# ==========================

@app.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect(
        url_for("login")
    )


# ==========================
# MAIN
# ==========================

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)
