import io
import json
import os
import zipfile
from datetime import datetime, timezone
from flask import current_app
from filelock import FileLock
from werkzeug.security import generate_password_hash

from utils.prompts import GENRES, DECISION_KEYS, DECISION_DISPLAY_NAMES, PROMPT_LANGUAGE


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _users_path():
    return current_app.config["USERS_FILE"]


def _student_path(username):
    return os.path.join(current_app.config["STUDENTS_DIR"], f"{username}.json")


def _lock(path):
    return FileLock(path + ".lock")


# ---------------------------------------------------------------------------
# Users (auth registry)
# ---------------------------------------------------------------------------

def load_users():
    path = _users_path()
    with _lock(path):
        with open(path, "r") as f:
            return json.load(f)


def save_users(data):
    path = _users_path()
    with _lock(path):
        with open(path, "w") as f:
            json.dump(data, f, indent=2)


def get_user(username):
    users = load_users()
    return users["users"].get(username)


def create_user(username, password, display_name, role="student"):
    users = load_users()
    if username in users["users"]:
        raise ValueError(f"Username '{username}' already exists.")
    users["users"][username] = {
        "password_hash": generate_password_hash(password, method="pbkdf2:sha256"),
        "role": role,
        "created_at": _now_iso(),
        "display_name": display_name,
    }
    save_users(users)


def update_password(username, new_password):
    users = load_users()
    if username not in users["users"]:
        raise ValueError(f"Username '{username}' not found.")
    users["users"][username]["password_hash"] = generate_password_hash(new_password, method="pbkdf2:sha256")
    save_users(users)


# ---------------------------------------------------------------------------
# Student data files
# ---------------------------------------------------------------------------

def _build_decision_entry(display_name):
    """Build a single blank decision entry."""
    return {
        "display_name": display_name,
        "decision": None,
        "reason": "",
        "submitted_at": None,
    }


def _build_genre_entry(genre_key):
    """Build the complete blank data structure for one genre."""
    genre_def = GENRES[genre_key]
    decisions = {
        key: _build_decision_entry(DECISION_DISPLAY_NAMES[key])
        for key in DECISION_KEYS
    }
    return {
        "status": "not_started",
        "guided_writing": {
            "title": "",
            "thesis_statement": "",
            "body_paragraphs": [
                {
                    "paragraph_number": i,
                    "topic_sentence": "",
                    "point_a": "",
                    "point_b": "",
                    "point_c": "",
                    "point_d": "",
                }
                for i in range(1, 4)
            ],
            "conclusion": "",
            "last_saved": None,
        },
        "independent_writing": {
            "initial_drafts": [],
            "final_drafts": [],
            "prompt_language_text": PROMPT_LANGUAGE,
            "prompt_moves_text": genre_def["prompt_moves"],
            "language_feedback": "",
            "moves_feedback": "",
            "decisions": decisions,
        },
    }


def initialize_student_file(username, display_name):
    """Create the student's JSON data file with the two-section structure."""
    genres_data = {
        genre_key: _build_genre_entry(genre_key)
        for genre_key in GENRES
    }
    data = {
        "username": username,
        "display_name": display_name,
        "created_at": _now_iso(),
        "last_updated": _now_iso(),
        "genres": genres_data,
    }
    path = _student_path(username)
    with _lock(path):
        with open(path, "w") as f:
            json.dump(data, f, indent=2)


def load_student(username):
    path = _student_path(username)
    with _lock(path):
        with open(path, "r") as f:
            return json.load(f)


def save_student(username, data):
    data["last_updated"] = _now_iso()
    path = _student_path(username)
    with _lock(path):
        with open(path, "w") as f:
            json.dump(data, f, indent=2)


def student_exists(username):
    return os.path.exists(_student_path(username))


# ---------------------------------------------------------------------------
# Guided writing
# ---------------------------------------------------------------------------

def save_guided_writing(username, genre, payload):
    """
    Save the guided writing outline fields.
    payload keys: title, thesis_statement, body_paragraphs (list of 3 dicts), conclusion
    Returns the updated guided_writing dict.
    """
    data = load_student(username)
    gw = data["genres"][genre]["guided_writing"]
    gw["title"] = payload.get("title", gw["title"])
    gw["thesis_statement"] = payload.get("thesis_statement", gw["thesis_statement"])
    if "body_paragraphs" in payload:
        for i, bp in enumerate(payload["body_paragraphs"]):
            if i < 3:
                for field in ("topic_sentence", "point_a", "point_b", "point_c", "point_d"):
                    gw["body_paragraphs"][i][field] = bp.get(field, gw["body_paragraphs"][i][field])
    gw["conclusion"] = payload.get("conclusion", gw["conclusion"])
    gw["last_saved"] = _now_iso()
    data["genres"][genre]["status"] = "in_progress"
    save_student(username, data)
    return gw


# ---------------------------------------------------------------------------
# Draft versioning
# ---------------------------------------------------------------------------

def append_draft_version(username, genre, text, draft_type="initial"):
    """
    Append a new draft version.
    draft_type: 'initial' | 'final'
    Returns the new version metadata.
    """
    data = load_student(username)
    iw = data["genres"][genre]["independent_writing"]
    key = "initial_drafts" if draft_type == "initial" else "final_drafts"
    drafts = iw[key]
    version_num = len(drafts) + 1
    saved_at = _now_iso()
    drafts.append({"version": version_num, "text": text, "saved_at": saved_at})
    data["genres"][genre]["status"] = "in_progress"
    save_student(username, data)
    return {"version": version_num, "saved_at": saved_at}


# ---------------------------------------------------------------------------
# AI feedback pastes
# ---------------------------------------------------------------------------

def save_ai_feedback_pastes(username, genre, language_feedback, moves_feedback):
    """
    Save the two pasted AI feedback textareas.
    Returns a dict with the saved values.
    """
    data = load_student(username)
    iw = data["genres"][genre]["independent_writing"]
    iw["language_feedback"] = language_feedback
    iw["moves_feedback"] = moves_feedback
    data["genres"][genre]["status"] = "in_progress"
    save_student(username, data)
    return {
        "language_feedback": iw["language_feedback"],
        "moves_feedback": iw["moves_feedback"],
    }


# ---------------------------------------------------------------------------
# Feedback decisions
# ---------------------------------------------------------------------------

TOTAL_DECISIONS = len(DECISION_KEYS)


def save_decision(username, genre, decision_key, decision, reason):
    """
    Save a single decision entry (accept/reject + reason).
    Returns the updated decision entry dict.
    """
    data = load_student(username)
    entry = data["genres"][genre]["independent_writing"]["decisions"][decision_key]
    entry["decision"] = decision or None
    entry["reason"] = reason
    entry["submitted_at"] = _now_iso()
    save_student(username, data)
    return entry


def count_completed_decisions(genre_data):
    """Return number of decision entries where decision is not None."""
    decisions = genre_data["independent_writing"]["decisions"]
    return sum(1 for d in decisions.values() if d["decision"] is not None)


# ---------------------------------------------------------------------------
# Admin utilities
# ---------------------------------------------------------------------------

def get_all_student_summaries():
    """Return a list of summary dicts for the admin dashboard."""
    users = load_users()
    summaries = []
    students_dir = current_app.config["STUDENTS_DIR"]
    for username, user_info in users["users"].items():
        if user_info["role"] != "student":
            continue
        path = os.path.join(students_dir, f"{username}.json")
        if not os.path.exists(path):
            summaries.append({
                "username": username,
                "display_name": user_info["display_name"],
                "genres_started": 0,
                "genres_complete": 0,
                "last_updated": user_info["created_at"],
            })
            continue
        with _lock(path):
            with open(path, "r") as f:
                data = json.load(f)
        genres_started = sum(
            1 for g in data["genres"].values() if g["status"] != "not_started"
        )
        genres_complete = sum(
            1 for g in data["genres"].values() if g["status"] == "complete"
        )
        summaries.append({
            "username": username,
            "display_name": user_info["display_name"],
            "genres_started": genres_started,
            "genres_complete": genres_complete,
            "last_updated": data.get("last_updated", user_info["created_at"]),
        })
    return summaries


def export_all_as_zip():
    """Return an io.BytesIO ZIP archive containing all student JSON files."""
    students_dir = current_app.config["STUDENTS_DIR"]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for fname in os.listdir(students_dir):
            if fname.endswith(".json"):
                fpath = os.path.join(students_dir, fname)
                zf.write(fpath, arcname=fname)
    buf.seek(0)
    return buf
