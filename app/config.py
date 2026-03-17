import os
from datetime import timedelta


def _build_mysql_uri():
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "3306")
    name = os.getenv("DB_NAME", "cancer_prediction")

    if os.getenv("USE_SQLITE", "0") == "1":
        base_dir = os.getenv("BASE_DIR", os.getcwd())
        sqlite_path = os.path.join(base_dir, "instance", "app.db")
        sqlite_path = sqlite_path.replace("\\", "/")
        return f"sqlite:///{sqlite_path}"

    if password:
        return f"mysql+pymysql://{user}:{password}@{host}:{port}/{name}"
    return f"mysql+pymysql://{user}@{host}:{port}/{name}"


class Config:
    def __init__(self):
        self.SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
        self.SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", _build_mysql_uri())
        self.SQLALCHEMY_TRACK_MODIFICATIONS = False
        self.REMEMBER_COOKIE_DURATION = timedelta(days=14)
        self.SESSION_COOKIE_HTTPONLY = True
        self.SESSION_COOKIE_SAMESITE = "Lax"
        self.SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"

        base_dir = os.getcwd()
        self.UPLOAD_FOLDER = os.getenv(
            "UPLOAD_FOLDER",
            os.path.join(base_dir, "instance", "uploads"),
        )
        self.MODEL_PATH = os.getenv(
            "MODEL_PATH",
            os.path.join(base_dir, "instance", "model.joblib"),
        )
        self.MODEL_META_PATH = os.getenv(
            "MODEL_META_PATH",
            os.path.join(base_dir, "instance", "model_meta.json"),
        )
