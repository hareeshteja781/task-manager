import math
import sqlite3
from functools import wraps
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from database import get_connection
from config import Config


tasks_bp = Blueprint("tasks", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


def build_filter_clause(search, status_filter, priority_filter):
    clauses = []
    params = []

    if search:
        term = f"%{search}%"
        clauses.append("(title LIKE ? OR description LIKE ? OR priority LIKE ?)")
        params.extend([term, term, term])

    if status_filter:
        clauses.append("status = ?")
        params.append(status_filter)

    if priority_filter:
        clauses.append("priority = ?")
        params.append(priority_filter)

    return clauses, params


def build_order_clause(sort_order):
    if sort_order == "priority":
        return "CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 WHEN 'Low' THEN 3 ELSE 4 END ASC, CASE WHEN due_date IS NULL THEN 1 ELSE 0 END ASC, due_date ASC, created_at DESC"
    if sort_order == "created_at":
        return "created_at DESC"
    return "CASE WHEN due_date IS NULL THEN 1 ELSE 0 END ASC, due_date ASC, created_at DESC"


@tasks_bp.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()
    sort_order = (request.args.get("sort", "due_date") or "due_date").strip().lower()
    if sort_order not in {"due_date", "created_at", "priority"}:
        sort_order = "due_date"

    page = max(1, request.args.get("page", 1, type=int) or 1)
    per_page = Config.PER_PAGE
    conn = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        clauses, params = build_filter_clause(search, status_filter, priority_filter)
        base_params = [user_id] + params

        query = "SELECT * FROM tasks WHERE user_id = ?"
        if clauses:
            query += " AND " + " AND ".join(clauses)
        query += f" ORDER BY {build_order_clause(sort_order)}"

        cursor.execute(query, tuple(base_params))
        all_tasks = cursor.fetchall()

        total = len(all_tasks)
        total_pages = max(1, math.ceil(total / per_page))
        page = min(page, total_pages)
        start = (page - 1) * per_page
        end = start + per_page
        tasks = all_tasks[start:end]

        cursor.execute("SELECT COUNT(*) AS count FROM tasks WHERE user_id = ?", (user_id,))
        total_tasks = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM tasks WHERE user_id = ? AND status = ?", (user_id, "Completed"))
        completed_tasks = cursor.fetchone()["count"]
        pending_tasks = total_tasks - completed_tasks

        cursor.execute("SELECT COUNT(*) AS count FROM tasks WHERE user_id = ? AND priority = ?", (user_id, "High"))
        high_priority_tasks = cursor.fetchone()["count"]
        completion_percentage = round((completed_tasks / total_tasks) * 100, 1) if total_tasks else 0.0

        return render_template(
            "dashboard.html",
            tasks=tasks,
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            pending_tasks=pending_tasks,
            high_priority_tasks=high_priority_tasks,
            completion_percentage=completion_percentage,
            search=search,
            status_filter=status_filter,
            priority_filter=priority_filter,
            sort_order=sort_order,
            page=page,
            total_pages=total_pages,
        )
    except sqlite3.Error as exc:
        flash(f"Unable to load dashboard: {exc}", "danger")
        return render_template("dashboard.html", tasks=[], total_tasks=0, completed_tasks=0, pending_tasks=0, high_priority_tasks=0, completion_percentage=0.0)
    finally:
        if conn is not None:
            conn.close()


@tasks_bp.route("/tasks/create", methods=["POST"])
@login_required
def create_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    status = request.form.get("status", "Pending")
    due_date = request.form.get("due_date", "")

    if not title:
        flash("Task title is required.", "danger")
        return redirect(url_for("tasks.dashboard"))
    if len(title) > 150:
        flash("Title must be 150 characters or fewer.", "danger")
        return redirect(url_for("tasks.dashboard"))
    if priority not in ["Low", "Medium", "High"]:
        flash("Invalid priority.", "danger")
        return redirect(url_for("tasks.dashboard"))
    if status not in ["Pending", "Completed"]:
        flash("Invalid status.", "danger")
        return redirect(url_for("tasks.dashboard"))

    conn = None
    try:
        if due_date:
            datetime.strptime(due_date, "%Y-%m-%d")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (user_id, title, description, priority, status, due_date) VALUES (?, ?, ?, ?, ?, ?)",
            (session["user_id"], title, description, priority, status, due_date or None),
        )
        conn.commit()
        flash("Task created successfully.", "success")
    except ValueError as exc:
        flash(f"Invalid due date: {exc}", "danger")
    except sqlite3.Error as exc:
        flash(f"Unable to create task: {exc}", "danger")
    finally:
        if conn is not None:
            conn.close()
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/tasks/<int:task_id>/update", methods=["POST"])
@login_required
def update_task(task_id):
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "Medium")
    status = request.form.get("status", "Pending")
    due_date = request.form.get("due_date", "")

    if not title:
        flash("Task title is required.", "danger")
        return redirect(url_for("tasks.dashboard"))

    conn = None
    try:
        if due_date:
            datetime.strptime(due_date, "%Y-%m-%d")
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE tasks SET title = ?, description = ?, priority = ?, status = ?, due_date = ? WHERE task_id = ? AND user_id = ?",
            (title, description, priority, status, due_date or None, task_id, session["user_id"]),
        )
        conn.commit()
        if cursor.rowcount == 0:
            flash("Task not found or you do not have permission to update it.", "warning")
        else:
            flash("Task updated successfully.", "success")
    except ValueError as exc:
        flash(f"Invalid due date: {exc}", "danger")
    except sqlite3.Error as exc:
        flash(f"Unable to update task: {exc}", "danger")
    finally:
        if conn is not None:
            conn.close()
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE task_id = ? AND user_id = ?", (task_id, session["user_id"]))
        conn.commit()
        if cursor.rowcount == 0:
            flash("Task not found or you do not have permission to delete it.", "warning")
        else:
            flash("Task deleted successfully.", "success")
    except sqlite3.Error as exc:
        flash(f"Unable to delete task: {exc}", "danger")
    finally:
        if conn is not None:
            conn.close()
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/tasks/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle_task(task_id):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM tasks WHERE task_id = ? AND user_id = ?", (task_id, session["user_id"]))
        task = cursor.fetchone()
        if task:
            new_status = "Completed" if task["status"] != "Completed" else "Pending"
            cursor.execute("UPDATE tasks SET status = ? WHERE task_id = ? AND user_id = ?", (new_status, task_id, session["user_id"]))
            conn.commit()
            flash("Task status updated.", "success")
        else:
            flash("Task not found.", "danger")
    except sqlite3.Error as exc:
        flash(f"Unable to update status: {exc}", "danger")
    finally:
        if conn is not None:
            conn.close()
    return redirect(url_for("tasks.dashboard"))


@tasks_bp.route("/api/tasks")
@login_required
def api_tasks():
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at DESC", (session["user_id"],))
        tasks = cursor.fetchall()
        return jsonify({"success": True, "tasks": [dict(task) for task in tasks]}), 200
    except sqlite3.Error as exc:
        return jsonify({"success": False, "message": str(exc)}), 500
    finally:
        if conn is not None:
            conn.close()
