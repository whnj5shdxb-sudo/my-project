# -*- coding: utf-8 -*-
"""
auth Blueprint – 登录 / 注册

把这个文件放在  whatsapp-auto-suite/app/ 目录下，
并确保在 app/__init__.py 中被导入并注册：

    from .auth import auth as auth_bp
    app.register_blueprint(auth_bp)
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from .extensions import db               # 你的 SQLAlchemy 实例（如果在别的文件里请改路径）
from .models import User                # 你的用户模型（自行调整 import）

# --------------------------- Blueprint ---------------------------
auth = Blueprint('auth', __name__)   # 名称必须是 “auth”

# --------------------------- 登录 ------------------------------
@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            flash('登录成功', 'success')
            # 这里可以写入 JWT、写入 session 等
            return redirect(url_for('dashboard'))   # ← 改成你的首页 endpoint
        flash('用户名或密码错误', 'error')
        return redirect(url_for('auth.login'))
    return render_template('login.html')


# --------------------------- 注册（新增） --------------------
@auth.route('/register', methods=['GET', 'POST'])
def register():
    """GET → 渲染注册表单；POST → 创建用户并跳转登录"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # 简单校验（实际项目请自行补全）
        if not username or not password:
            flash('用户名和密码不能为空', 'error')
            return redirect(url_for('auth.register'))

        # 检查是否已存在
        if User.query.filter_by(username=username).first():
            flash('该用户名已被占用', 'error')
            return redirect(url_for('auth.register'))

        # 创建新用户（请根据自己的模型实现 set_password/密码哈希）
        new_user = User(username=username)
        # 如果模型里没有 set_password 方法，请自行实现密码哈希
        if hasattr(new_user, 'set_password'):
            new_user.set_password(password)
        else:
            # 直接存明文（仅示例，**强烈不推荐**）
            new_user.password = password

        db.session.add(new_user)
        db.session.commit()

        flash('注册成功，请登录', 'success')
        return redirect(url_for('auth.login'))

    # GET → 渲染注册页面
    return render_template('register.html')
