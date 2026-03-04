from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from app.models import db, User
from app.models import Role, UserRole
import jwt
import os
from datetime import datetime, timedelta

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.is_json:
            data = request.get_json(silent=True) or {}
            username = data.get("username")
            password = data.get("password")
            if not username or not password:
                return jsonify({"error": "username and password required"}), 400
            user = User.query.filter_by(username=username).first()
            if not user or not check_password_hash(user.password_hash, password):
                return jsonify({"error": "invalid credentials"}), 401
            payload = {
                "sub": user.id,
                "username": user.username,
                "exp": datetime.utcnow() + timedelta(hours=24),
            }
            token = jwt.encode(payload, os.getenv("SECRET_KEY", "dev"), algorithm="HS256")
            return jsonify({"token": token})
        return redirect(url_for("index"))
    return render_template("login.html")
