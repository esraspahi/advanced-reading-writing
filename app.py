import os
from flask import Flask, redirect, url_for, session
from config import Config, ProductionConfig


def create_app():
    app = Flask(__name__)
    cfg = ProductionConfig if os.environ.get("FLASK_ENV") == "production" else Config
    app.config.from_object(cfg)

    # Ensure data directories exist
    os.makedirs(app.config["STUDENTS_DIR"], exist_ok=True)

    # Initialize users.json if it doesn't exist
    users_file = app.config["USERS_FILE"]
    if not os.path.exists(users_file):
        import json
        from werkzeug.security import generate_password_hash
        from datetime import datetime, timezone
        initial = {
            "users": {
                "admin": {
                    "password_hash": generate_password_hash("admin", method="pbkdf2:sha256"),
                    "role": "admin",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "display_name": "Administrator"
                }
            }
        }
        with open(users_file, "w") as f:
            json.dump(initial, f, indent=2)

    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.route("/")
    def index():
        if "username" in session:
            if session.get("role") == "admin":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("student.dashboard"))
        return redirect(url_for("auth.login"))

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
