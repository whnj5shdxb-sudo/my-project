from flask import Blueprint, jsonify
from datetime import datetime
import os
import platform
import sqlite3

health_bp = Blueprint("health", __name__)


@health_bp.route("/health")
def health():
    return jsonify({"status": "healthy", "timestamp": str(datetime.now())}), 200


@health_bp.route("/health/system")
def health_system():
    db_url = os.getenv("DATABASE_URL", "")
    db_ok = True
    db_error = ""

    # Only do a lightweight SQLite ping here. For other DB engines, report unknown.
    if db_url.startswith("sqlite:///"):
        try:
            db_path = db_url.replace("sqlite:///", "", 1)
            conn = sqlite3.connect(db_path, timeout=2)
            conn.execute("SELECT 1")
            conn.close()
        except Exception as exc:
            db_ok = False
            db_error = str(exc)

    return jsonify(
        {
            "status": "ok" if db_ok else "degraded",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "service": "whatsapp-auto-suite",
            "python": platform.python_version(),
            "os": platform.platform(),
            "database": {
                "engine": "sqlite" if db_url.startswith("sqlite:///") else "unknown",
                "ok": db_ok,
                "error": db_error,
            },
        }
    ), (200 if db_ok else 503)
