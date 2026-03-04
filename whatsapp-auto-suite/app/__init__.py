from flask import Flask, request, g, jsonify
try:
    from flask_migrate import Migrate  # optional during lightweight scripts
except Exception:
    Migrate = None
try:
    from flask_socketio import SocketIO
except Exception:
    class SocketIO:  # noqa: N801 - fallback no-op
        def init_app(self, app):
            pass
try:
    from celery import Celery
except Exception:
    class _Celery:  # minimal fallback
        def __init__(self, *args, **kwargs):
            class _Conf:
                def update(self, *a, **k):
                    pass
            self.conf = _Conf()
    Celery = _Celery
from .models import db, LicenseKey
try:
    # Ensure optional models are registered before create_all() runs.
    from . import models_ekyc  # noqa: F401
except Exception:
    pass
try:
    from flask_cors import CORS
except Exception:
    def CORS(app, **kwargs):  # type: ignore
        return None
import os
import time
from sqlalchemy import inspect, text
from .utils.audit import write_audit
from .utils.auth import verify_jwt
try:
    import sentry_sdk
    from sentry_sdk.integrations.flask import FlaskIntegration
except Exception:
    sentry_sdk = None
    FlaskIntegration = None


socketio = SocketIO()
celery = Celery("whatsapp_auto_suite")


def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object("config.Config")
    cors_origins_raw = app.config.get("CORS_ORIGINS", "*")
    cors_origins = (
        [x.strip() for x in cors_origins_raw.split(",") if x.strip()]
        if isinstance(cors_origins_raw, str) and cors_origins_raw != "*"
        else "*"
    )
    CORS(app, resources={r"/api/*": {"origins": cors_origins}})
    dsn = os.getenv("SENTRY_DSN")
    if dsn and sentry_sdk and FlaskIntegration:
        sentry_sdk.init(dsn=dsn, integrations=[FlaskIntegration()])

    db.init_app(app)
    if Migrate:
        Migrate(app, db)

    # Ensure tables exist for local preview/dev runs. This is safe for SQLite and
    # creates newly added tables (it won't migrate existing ones).
    with app.app_context():
        try:
            db.create_all()
            # Lightweight compatibility migration for existing SQLite installs.
            inspector = inspect(db.engine)
            if "user" in inspector.get_table_names():
                cols = {c["name"] for c in inspector.get_columns("user")}
                if "email" not in cols:
                    db.session.execute(text("ALTER TABLE user ADD COLUMN email VARCHAR(255)"))
                if "email_verified" not in cols:
                    db.session.execute(text("ALTER TABLE user ADD COLUMN email_verified BOOLEAN DEFAULT 0 NOT NULL"))
                db.session.commit()
            raw_keys = os.getenv("LICENSE_KEYS", "CARTIER-TRIAL-2026").strip()
            if raw_keys:
                for key in [k.strip() for k in raw_keys.split(",") if k.strip()]:
                    if not LicenseKey.query.filter_by(key=key).first():
                        db.session.add(LicenseKey(key=key, status="available", plan="standard"))
                db.session.commit()
        except Exception:
            pass
    socketio.init_app(app)
    celery.conf.update(
        broker_url=app.config.get("CELERY_BROKER_URL"),
        result_backend=app.config.get("CELERY_RESULT_BACKEND"),
    )

    from .routes.auth_routes import auth_bp
    from .routes.account_routes import account_bp
    from .routes.group_task_routes import group_task_bp
    from .routes.message_routes import message_bp
    from .routes.health_check import health_bp
    from .routes.manual_routes import manual_bp
    from .routes.tag_routes import tag_bp
    from .routes.group_routes import group_bp
    from .routes.community_routes import community_bp
    from .routes.import_log_routes import import_log_bp
    from .routes.proxy_routes import proxy_bp
    from .routes.data_filter_routes import data_filter_bp
    from .routes.protocol_register_routes import protocol_register_bp
    from .routes.ekyc_routes import ekyc_bp
    from .routes.fingerprint_routes import fingerprint_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(account_bp, url_prefix="/api/accounts")
    app.register_blueprint(group_task_bp, url_prefix="/api/group-tasks")
    app.register_blueprint(message_bp, url_prefix="/api/messages")
    app.register_blueprint(tag_bp, url_prefix="/api/tags")
    app.register_blueprint(group_bp, url_prefix="/api/groups")
    app.register_blueprint(community_bp, url_prefix="/api/communities")
    app.register_blueprint(import_log_bp, url_prefix="/api/import-logs")
    app.register_blueprint(proxy_bp, url_prefix="/api/proxies")
    app.register_blueprint(data_filter_bp, url_prefix="/api/data-filter")
    app.register_blueprint(protocol_register_bp, url_prefix="/api/protocol-register")
    app.register_blueprint(ekyc_bp, url_prefix="/api/ekyc")
    app.register_blueprint(fingerprint_bp, url_prefix="/api/fingerprints")
    app.register_blueprint(health_bp)
    app.register_blueprint(manual_bp)

    @app.before_request
    def _request_start_timer():
        g._request_started_at = time.time()

    @app.before_request
    def _require_api_auth():
        path = request.path or ""
        if request.method == "OPTIONS":
            return None
        if not path.startswith("/api/"):
            return None

        exempt_paths = app.config.get("AUTH_EXEMPT_PATHS", set())
        if path in exempt_paths:
            return None

        token = request.headers.get("Authorization")
        payload = verify_jwt(token)
        if not payload:
            return jsonify({"error": "unauthorized"}), 401
        g.user = payload
        return None

    @app.after_request
    def _audit_response(response):
        elapsed_ms = 0
        try:
            started = getattr(g, "_request_started_at", None)
            if started:
                elapsed_ms = int((time.time() - started) * 1000)
        except Exception:
            elapsed_ms = 0

        path = request.path or ""
        # Only audit API calls to keep logs focused.
        if path.startswith("/api/"):
            write_audit(
                {
                    "method": request.method,
                    "path": path,
                    "status_code": response.status_code,
                    "duration_ms": elapsed_ms,
                    "ip": (request.headers.get("X-Forwarded-For") or request.remote_addr or "").split(",")[0].strip(),
                    "user_agent": request.headers.get("User-Agent", ""),
                }
            )
        for header_key, header_value in app.config.get("SECURITY_HEADERS", {}).items():
            if header_key and header_value:
                response.headers.setdefault(header_key, header_value)
        return response

    @app.route("/")
    def index():
        return __import__("flask").render_template("index.html")

    @app.get("/init-db")
    def init_db():
        with app.app_context():
            db.create_all()
        return {"status": "ok"}

    return app
