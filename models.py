from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


# ==========================
# User Model
# ==========================

class User(UserMixin, db.Model):

    __tablename__ = "user"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(50),
        default="Employee"
    )

    def __repr__(self):
        return f"<User {self.username}>"



# ==========================
# Project Model
# ==========================

class Project(db.Model):

    __tablename__ = "project"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text
    )

    status = db.Column(
        db.String(50),
        default="Active"
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("user.id")
    )

    def __repr__(self):
        return f"<Project {self.title}>"



# ==========================
# Task Model
# ==========================

class Task(db.Model):

    __tablename__ = "task"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text
    )

    priority = db.Column(
        db.String(20),
        default="Medium"
    )

    status = db.Column(
        db.String(20),
        default="Todo"
    )

    assigned_to = db.Column(
        db.String(100)
    )

    project_id = db.Column(
        db.Integer,
        db.ForeignKey("project.id")
    )

    def __repr__(self):
        return f"<Task {self.title}>"