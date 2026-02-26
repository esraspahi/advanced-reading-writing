import os
from datetime import datetime, timezone

from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, send_file, abort, jsonify, current_app
)

from utils.auth import admin_required
from utils.data_store import (
    load_users, create_user, update_password,
    load_student, student_exists, initialize_student_file,
    get_all_student_summaries, export_all_as_zip,
    count_completed_decisions, TOTAL_DECISIONS,
)
from utils.prompts import GENRES, DECISION_KEYS

admin_bp = Blueprint("admin", __name__)


@admin_bp.before_request
@admin_required
def require_admin():
    pass


@admin_bp.route("/")
@admin_bp.route("/dashboard")
def dashboard():
    summaries = get_all_student_summaries()
    return render_template("admin/dashboard.html", summaries=summaries)


@admin_bp.route("/student/<username>")
def student_detail(username):
    if not student_exists(username):
        abort(404)
    data = load_student(username)
    genre_info = {}
    for genre_key, genre_data in data["genres"].items():
        completed = count_completed_decisions(genre_data)
        iw = genre_data["independent_writing"]
        genre_info[genre_key] = {
            "display_name": GENRES[genre_key]["display_name"],
            "status": genre_data["status"],
            "initial_draft_count": len(iw["initial_drafts"]),
            "final_draft_count": len(iw["final_drafts"]),
            "decisions_completed": completed,
            "total_decisions": TOTAL_DECISIONS,
            "guided_writing": genre_data["guided_writing"],
            "independent_writing": iw,
        }
    return render_template(
        "admin/student_detail.html",
        student=data,
        genre_info=genre_info,
        genres=GENRES,
        decision_keys=DECISION_KEYS,
    )


@admin_bp.route("/create_student", methods=["GET", "POST"])
def create_student():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip()

        if not username or not password or not display_name:
            error = "All fields are required."
        elif not username.isalnum():
            error = "Username must contain only letters and numbers."
        else:
            try:
                create_user(username, password, display_name, role="student")
                initialize_student_file(username, display_name)
                flash(f"Student account '{username}' created successfully.", "success")
                return redirect(url_for("admin.dashboard"))
            except ValueError as e:
                error = str(e)

    return render_template("admin/create_student.html", error=error)


@admin_bp.route("/reset_password", methods=["GET", "POST"])
def reset_password():
    users = load_users()
    students = {
        u: info for u, info in users["users"].items() if info["role"] == "student"
    }
    error = None
    success = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        new_password = request.form.get("new_password", "")
        if not username or not new_password:
            error = "Both fields are required."
        elif username not in users["users"]:
            error = "Username not found."
        else:
            update_password(username, new_password)
            success = f"Password for '{username}' has been reset."

    return render_template(
        "admin/reset_password.html",
        students=students,
        error=error,
        success=success,
    )


@admin_bp.route("/export/student/<username>")
def export_student(username):
    if not student_exists(username):
        abort(404)
    path = os.path.join(current_app.config["STUDENTS_DIR"], f"{username}.json")
    return send_file(
        path,
        as_attachment=True,
        download_name=f"{username}.json",
        mimetype="application/json",
    )


@admin_bp.route("/export/all")
def export_all():
    buf = export_all_as_zip()
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    return send_file(
        buf,
        as_attachment=True,
        download_name=f"all_students_{timestamp}.zip",
        mimetype="application/zip",
    )
