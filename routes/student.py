from flask import (
    Blueprint, render_template, request, redirect,
    url_for, session, jsonify, abort
)

from utils.auth import student_required
from utils.data_store import (
    load_student,
    append_draft_version,
    save_guided_writing,
    save_ai_feedback_pastes,
    save_decision,
    count_completed_decisions,
    TOTAL_DECISIONS,
)
from utils.prompts import GENRES, DECISION_KEYS, DECISION_DISPLAY_NAMES

student_bp = Blueprint("student", __name__)

VALID_GENRES = set(GENRES.keys())


def _get_valid_genre(genre):
    if genre not in VALID_GENRES:
        abort(404)
    return genre


@student_bp.route("/dashboard")
@student_required
def dashboard():
    username = session["username"]
    data = load_student(username)
    genre_cards = []
    for genre_key, genre_def in GENRES.items():
        genre_data = data["genres"][genre_key]
        completed = count_completed_decisions(genre_data)
        iw = genre_data["independent_writing"]
        gw = genre_data["guided_writing"]
        guided_started = any([
            gw["title"],
            gw["thesis_statement"],
            gw["conclusion"],
            any(bp["topic_sentence"] for bp in gw["body_paragraphs"]),
        ])
        genre_cards.append({
            "key": genre_key,
            "display_name": genre_def["display_name"],
            "description": genre_def["description"],
            "status": genre_data["status"],
            "initial_draft_count": len(iw["initial_drafts"]),
            "final_draft_count": len(iw["final_drafts"]),
            "decisions_completed": completed,
            "total_decisions": TOTAL_DECISIONS,
            "guided_started": guided_started,
        })
    return render_template("student/dashboard.html", genre_cards=genre_cards)


@student_bp.route("/essay/<genre>")
@student_required
def genre_home(genre):
    _get_valid_genre(genre)
    username = session["username"]
    data = load_student(username)
    genre_data = data["genres"][genre]
    completed = count_completed_decisions(genre_data)
    iw = genre_data["independent_writing"]
    gw = genre_data["guided_writing"]
    guided_started = any([
        gw["title"],
        gw["thesis_statement"],
        gw["conclusion"],
        any(bp["topic_sentence"] for bp in gw["body_paragraphs"]),
    ])
    return render_template(
        "student/genre_home.html",
        genre_key=genre,
        genre=GENRES[genre],
        genre_data=genre_data,
        guided_started=guided_started,
        initial_draft_count=len(iw["initial_drafts"]),
        final_draft_count=len(iw["final_drafts"]),
        decisions_completed=completed,
        total_decisions=TOTAL_DECISIONS,
    )


@student_bp.route("/essay/<genre>/guided")
@student_required
def guided_writing(genre):
    _get_valid_genre(genre)
    username = session["username"]
    data = load_student(username)
    gw = data["genres"][genre]["guided_writing"]
    return render_template(
        "student/guided_writing.html",
        genre_key=genre,
        genre=GENRES[genre],
        guided=gw,
    )


@student_bp.route("/essay/<genre>/guided/save", methods=["POST"])
@student_required
def save_guided(genre):
    _get_valid_genre(genre)
    username = session["username"]
    body = request.get_json(silent=True) or {}
    updated = save_guided_writing(username, genre, body)
    return jsonify({"success": True, "last_saved": updated["last_saved"]})


@student_bp.route("/essay/<genre>/independent")
@student_required
def independent_writing(genre):
    _get_valid_genre(genre)
    username = session["username"]
    data = load_student(username)
    genre_data = data["genres"][genre]
    iw = genre_data["independent_writing"]
    initial_drafts = iw["initial_drafts"]
    final_drafts = iw["final_drafts"]
    current_initial = initial_drafts[-1]["text"] if initial_drafts else ""
    current_final = final_drafts[-1]["text"] if final_drafts else ""
    completed = count_completed_decisions(genre_data)
    return render_template(
        "student/independent_writing.html",
        genre_key=genre,
        genre=GENRES[genre],
        iw=iw,
        current_initial=current_initial,
        current_final=current_final,
        initial_drafts=initial_drafts,
        final_drafts=final_drafts,
        decision_keys=DECISION_KEYS,
        decision_display_names=DECISION_DISPLAY_NAMES,
        total_decisions=TOTAL_DECISIONS,
        completed_decisions=completed,
    )


@student_bp.route("/essay/<genre>/save", methods=["POST"])
@student_required
def save_draft(genre):
    _get_valid_genre(genre)
    username = session["username"]
    body = request.get_json(silent=True) or {}
    text = body.get("text", "")
    draft_type = body.get("draft_type", "initial")
    if draft_type not in ("initial", "final"):
        draft_type = "initial"
    result = append_draft_version(username, genre, text, draft_type=draft_type)
    return jsonify(result)


@student_bp.route("/essay/<genre>/ai_feedback/save", methods=["POST"])
@student_required
def save_ai_feedback(genre):
    _get_valid_genre(genre)
    username = session["username"]
    body = request.get_json(silent=True) or {}
    result = save_ai_feedback_pastes(
        username, genre,
        body.get("language_feedback", ""),
        body.get("moves_feedback", ""),
    )
    return jsonify({"success": True, **result})


@student_bp.route("/essay/<genre>/decision/<decision_key>", methods=["POST"])
@student_required
def save_decision_route(genre, decision_key):
    _get_valid_genre(genre)
    if decision_key not in DECISION_KEYS:
        abort(404)
    username = session["username"]
    body = request.get_json(silent=True) or {}
    updated = save_decision(
        username, genre, decision_key,
        body.get("decision"),
        body.get("reason", ""),
    )
    return jsonify({"success": True, "entry": updated})
