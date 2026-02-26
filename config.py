import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# DATA_DIR can be overridden via environment variable to point at a
# persistent disk on hosted platforms (e.g. Render).
_default_data_dir = os.path.join(BASE_DIR, "data")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    DATA_DIR = os.environ.get("DATA_DIR", _default_data_dir)
    STUDENTS_DIR = os.path.join(DATA_DIR, "students")
    USERS_FILE = os.path.join(DATA_DIR, "users.json")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = False  # Set to True in production (requires HTTPS)


class ProductionConfig(Config):
    SESSION_COOKIE_SECURE = True
