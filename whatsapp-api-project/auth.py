from flask import Blueprint, request, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from models import User
from services.user_service import user_service

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = user_service.authenticate_user(username, password)
        if user:
            login_user(user)
            flash("登录成功！", "success")
            return redirect(url_for("main.dashboard"))
        else:
            flash("用户名或密码错误", "error")
    return render_template("login.html")


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        phone_number = request.form.get("phone_number")
        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash("用户名或邮箱已存在", "error")
            return render_template("register.html")
        user = user_service.create_user(username, email, password, phone_number)
        if user:
            flash("注册成功！请登录。", "success")
            return redirect(url_for("auth.login"))
        else:
            flash("注册失败，请重试", "error")
    return render_template("register.html")


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("您已成功退出登录", "info")
    return redirect(url_for("auth.login"))

