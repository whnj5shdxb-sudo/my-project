from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, User
from app.models import Role, UserRole, LicenseKey, EmailCode
import jwt
import os
import random
import smtplib
from email.message import EmailMessage
from datetime import datetime, timedelta
from collections import defaultdict
import time

auth_bp = Blueprint("auth", __name__)
_LOGIN_FAIL_WINDOW_SECONDS = 10 * 60
_LOGIN_LOCK_SECONDS = 5 * 60
_LOGIN_MAX_FAILS = 8
_EMAIL_CODE_EXPIRES_MINUTES = 10
_LOGIN_FAIL_BUCKET = defaultdict(list)
_LOGIN_LOCK_UNTIL = {}


def _issue_token(user):
    payload = {
        "sub": user.id,
        "username": user.username,
        "email": user.email,
        "exp": datetime.utcnow() + timedelta(hours=24),
    }
    return jwt.encode(payload, os.getenv("SECRET_KEY", "dev"), algorithm="HS256")


def _license_is_activated():
    now = datetime.utcnow()
    key = (
        LicenseKey.query.filter(LicenseKey.status == "activated")
        .order_by(LicenseKey.activated_at.desc())
        .first()
    )
    if not key:
        return False
    if key.expires_at and key.expires_at < now:
        key.status = "expired"
        db.session.commit()
        return False
    return True


def _send_email(to_email, subject, content):
    host = os.getenv("SMTP_HOST", "").strip()
    sender = os.getenv("SMTP_SENDER", "").strip() or os.getenv("SMTP_USER", "").strip()
    if not host or not sender:
        return False

    port = int(os.getenv("SMTP_PORT", "587"))
    username = os.getenv("SMTP_USER", "").strip()
    password = os.getenv("SMTP_PASS", "").strip()
    use_tls = os.getenv("SMTP_USE_TLS", "1").strip() != "0"

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_email
    msg.set_content(content)

    with smtplib.SMTP(host, port, timeout=15) as server:
        if use_tls:
            server.starttls()
        if username and password:
            server.login(username, password)
        server.send_message(msg)
    return True


def _create_email_code(email, purpose):
    code = f"{random.randint(0, 999999):06d}"
    rec = EmailCode(
        email=email,
        purpose=purpose,
        code=code,
        expires_at=datetime.utcnow() + timedelta(minutes=_EMAIL_CODE_EXPIRES_MINUTES),
    )
    db.session.add(rec)
    db.session.commit()
    return rec


def _consume_email_code(email, purpose, code):
    now = datetime.utcnow()
    rec = (
        EmailCode.query.filter_by(email=email, purpose=purpose, code=code)
        .order_by(EmailCode.created_at.desc())
        .first()
    )
    if not rec:
        return None, "invalid code"
    if rec.used_at:
        return None, "code already used"
    if rec.expires_at < now:
        return None, "code expired"
    rec.used_at = now
    db.session.commit()
    return rec, ""


def _client_login_key(username):
    ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "unknown").split(",")[0].strip()
    return f"{username or 'unknown'}@{ip}"


def _is_locked(key):
    now = time.time()
    lock_until = _LOGIN_LOCK_UNTIL.get(key, 0)
    if lock_until > now:
        return int(lock_until - now)
    return 0


def _record_login_failure(key):
    now = time.time()
    bucket = [ts for ts in _LOGIN_FAIL_BUCKET.get(key, []) if now - ts <= _LOGIN_FAIL_WINDOW_SECONDS]
    bucket.append(now)
    _LOGIN_FAIL_BUCKET[key] = bucket
    if len(bucket) >= _LOGIN_MAX_FAILS:
        _LOGIN_LOCK_UNTIL[key] = now + _LOGIN_LOCK_SECONDS
        _LOGIN_FAIL_BUCKET[key] = []


def _clear_login_state(key):
    _LOGIN_FAIL_BUCKET.pop(key, None)
    _LOGIN_LOCK_UNTIL.pop(key, None)


@auth_bp.get("/status")
def status():
    # Used by the desktop app to decide whether to show first-run setup.
    return jsonify(
        {
            "initialized": User.query.count() > 0,
            "license_activated": _license_is_activated(),
        }
    )


@auth_bp.get("/license/status")
def license_status():
    now = datetime.utcnow()
    key = (
        LicenseKey.query.filter(LicenseKey.status == "activated")
        .order_by(LicenseKey.activated_at.desc())
        .first()
    )
    active = _license_is_activated()
    return jsonify(
        {
            "activated": active,
            "plan": key.plan if key else "",
            "expires_at": key.expires_at.isoformat() + "Z" if key and key.expires_at else None,
            "issued_to_email": key.issued_to_email if key else "",
            "server_time": now.isoformat() + "Z",
        }
    )


@auth_bp.post("/license/activate")
def activate_license():
    data = request.get_json(silent=True) or {}
    license_key = (data.get("license_key") or "").strip()
    email = (data.get("email") or "").strip().lower()
    device_id = (data.get("device_id") or "").strip()
    if not license_key or not email:
        return jsonify({"error": "license_key and email required"}), 400

    rec = LicenseKey.query.filter_by(key=license_key).first()
    if not rec:
        return jsonify({"error": "invalid license key"}), 404

    now = datetime.utcnow()
    if rec.status == "expired" or (rec.expires_at and rec.expires_at < now):
        rec.status = "expired"
        db.session.commit()
        return jsonify({"error": "license expired"}), 403

    if rec.status == "activated":
        # Idempotent activation for same seat.
        if rec.issued_to_email == email and (not rec.activated_device or rec.activated_device == device_id):
            return jsonify({"activated": True, "plan": rec.plan}), 200
        return jsonify({"error": "license already in use"}), 409

    rec.status = "activated"
    rec.issued_to_email = email
    rec.activated_device = device_id or None
    rec.activated_at = now
    if not rec.expires_at:
        rec.expires_at = now + timedelta(days=int(os.getenv("LICENSE_DEFAULT_DAYS", "365")))
    db.session.commit()
    return jsonify({"activated": True, "plan": rec.plan, "expires_at": rec.expires_at.isoformat() + "Z"})


@auth_bp.route("/setup", methods=["POST"])
def setup():
    # First-run setup: allow creating the initial admin user exactly once.
    if User.query.count() > 0:
        return jsonify({"error": "already initialized"}), 409

    data = request.get_json(silent=True) or {}
    if not _license_is_activated():
        return jsonify({"error": "license not activated"}), 402

    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not username or not password or not email:
        return jsonify({"error": "username, email and password required"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "username taken"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "email taken"}), 409

    user = User(
        username=username,
        email=email,
        email_verified=True,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()

    # Create "admin" role and link it.
    role = Role.query.filter_by(name="admin").first()
    if not role:
        role = Role(name="admin")
        db.session.add(role)
        db.session.commit()
    if not UserRole.query.filter_by(user_id=user.id, role_id=role.id).first():
        db.session.add(UserRole(user_id=user.id, role_id=role.id))
        db.session.commit()

    token = _issue_token(user)
    return jsonify({"token": token, "user": {"username": user.username, "email": user.email}})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.is_json:
            data = request.get_json(silent=True) or {}
            if not _license_is_activated():
                return jsonify({"error": "license not activated"}), 402

            username = (data.get("username") or "").strip()
            password = data.get("password")
            if not username or not password:
                return jsonify({"error": "username and password required"}), 400
            key = _client_login_key(username)
            retry_after = _is_locked(key)
            if retry_after > 0:
                return jsonify({"error": "too many attempts", "retry_after": retry_after}), 429
            user = User.query.filter((User.username == username) | (User.email == username.lower())).first()
            if not user or not check_password_hash(user.password_hash, password):
                _record_login_failure(key)
                return jsonify({"error": "invalid credentials"}), 401
            if user.email and not user.email_verified:
                return jsonify({"error": "email not verified"}), 403
            _clear_login_state(key)
            token = _issue_token(user)
            return jsonify({"token": token, "user": {"username": user.username, "email": user.email}})
        return redirect(url_for("index"))
    return render_template("login.html")


@auth_bp.post("/request-email-code")
def request_email_code():
    if not _license_is_activated():
        return jsonify({"error": "license not activated"}), 402

    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    purpose = (data.get("purpose") or "login").strip().lower()
    if not email:
        return jsonify({"error": "email required"}), 400
    if purpose not in {"login", "reset"}:
        return jsonify({"error": "invalid purpose"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "email not found"}), 404
    if not user.email_verified and purpose == "login":
        return jsonify({"error": "email not verified"}), 403

    rec = _create_email_code(email, purpose)
    content = (
        f"Your verification code is {rec.code}. "
        f"It will expire in {_EMAIL_CODE_EXPIRES_MINUTES} minutes."
    )
    sent = False
    try:
        sent = _send_email(email, "Cartier&Miller Verification Code", content)
    except Exception:
        sent = False

    payload = {"sent": sent}
    if os.getenv("APP_ENV", "development").lower() != "production":
        payload["preview_code"] = rec.code
    return jsonify(payload), 200


@auth_bp.post("/email-login")
def email_login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    code = (data.get("code") or "").strip()
    if not email or not code:
        return jsonify({"error": "email and code required"}), 400
    _, err = _consume_email_code(email, "login", code)
    if err:
        return jsonify({"error": err}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "email not found"}), 404
    if not user.email_verified:
        return jsonify({"error": "email not verified"}), 403

    token = _issue_token(user)
    return jsonify({"token": token, "user": {"username": user.username, "email": user.email}})


@auth_bp.post("/request-password-reset")
def request_password_reset():
    if not _license_is_activated():
        return jsonify({"error": "license not activated"}), 402

    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    if not email:
        return jsonify({"error": "email required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "email not found"}), 404

    rec = _create_email_code(email, "reset")
    content = (
        f"Your password reset code is {rec.code}. "
        f"It will expire in {_EMAIL_CODE_EXPIRES_MINUTES} minutes."
    )
    sent = False
    try:
        sent = _send_email(email, "Cartier&Miller Password Reset", content)
    except Exception:
        sent = False

    payload = {"sent": sent}
    if os.getenv("APP_ENV", "development").lower() != "production":
        payload["preview_code"] = rec.code
    return jsonify(payload), 200


@auth_bp.post("/reset-password")
def reset_password():
    if not _license_is_activated():
        return jsonify({"error": "license not activated"}), 402

    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    code = (data.get("code") or "").strip()
    new_password = data.get("new_password") or ""
    if not email or not code or not new_password:
        return jsonify({"error": "email, code and new_password required"}), 400
    if len(new_password) < 8:
        return jsonify({"error": "password too short"}), 400

    _, err = _consume_email_code(email, "reset", code)
    if err:
        return jsonify({"error": err}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "email not found"}), 404
    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    return jsonify({"ok": True})
