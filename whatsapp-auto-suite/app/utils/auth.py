import os
import jwt
from flask import request, jsonify, g
from functools import wraps
from app.models import UserRole, Role


def _get_token_from_request():
    raw = request.headers.get("Authorization") or ""
    raw = raw.strip()
    if raw.lower().startswith("bearer "):
        return raw[7:].strip()
    return raw or None


def verify_jwt(token):
    if not token:
        return None
    if isinstance(token, str) and token.lower().startswith("bearer "):
        token = token[7:].strip()
    secret = os.getenv("SECRET_KEY", "dev")
    try:
        return jwt.decode(token, secret, algorithms=["HS256"])
    except Exception:
        return None


def require_role(required_role):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            token = _get_token_from_request()
            payload = verify_jwt(token)
            if not payload:
                return jsonify({"error": "unauthorized"}), 401

            user_id = payload.get("sub")
            if not user_id:
                return jsonify({"error": "unauthorized"}), 401

            role = Role.query.filter_by(name=required_role).first()
            if not role:
                return jsonify({"error": "forbidden"}), 403

            has_role = (
                UserRole.query.filter_by(user_id=user_id, role_id=role.id).first()
                is not None
            )
            if not has_role:
                return jsonify({"error": "forbidden"}), 403

            g.user = payload
            return fn(*args, **kwargs)
        return decorator
    return wrapper


def require_auth(fn):
    @wraps(fn)
    def decorator(*args, **kwargs):
        token = _get_token_from_request()
        payload = verify_jwt(token)
        if not payload:
            return jsonify({"error": "unauthorized"}), 401
        g.user = payload
        return fn(*args, **kwargs)
    return decorator
