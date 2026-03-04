from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=True)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class LicenseKey(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(128), unique=True, nullable=False)
    status = db.Column(db.String(32), default="available", nullable=False)  # available/activated/expired
    plan = db.Column(db.String(32), default="standard", nullable=False)
    issued_to_email = db.Column(db.String(255), nullable=True)
    activated_device = db.Column(db.String(255), nullable=True)
    activated_at = db.Column(db.DateTime, nullable=True)
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class EmailCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    purpose = db.Column(db.String(32), nullable=False)  # login/reset
    code = db.Column(db.String(16), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(255), unique=True, nullable=False) # Increased length for full protocols
    label = db.Column(db.String(64))
    status = db.Column(db.String(32), default="active") # active, offline, banned
    avatar = db.Column(db.String(255))
    wind_control = db.Column(db.String(32), default="normal") # normal, risk
    ip_group = db.Column(db.String(64))
    version = db.Column(db.String(32), default="personal") # business, personal
    bind_cs = db.Column(db.String(64))
    two_fa = db.Column(db.String(64))
    is_hold = db.Column(db.Boolean, default=False)
    tag_id = db.Column(db.Integer, db.ForeignKey("tag.id"))
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class GroupTask(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    status = db.Column(db.String(32), default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class MessageLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey("account.id"))
    content = db.Column(db.Text)
    status = db.Column(db.String(32), default="queued")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Role(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)


class UserRole(db.Model):
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey("role.id"), primary_key=True)


class Tag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    color = db.Column(db.String(32))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Group(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    link = db.Column(db.String(512))
    status = db.Column(db.String(32), default="active")
    tag_id = db.Column(db.Integer, db.ForeignKey("tag.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Community(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    status = db.Column(db.String(32), default="pending")  # pending/approved/rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ImportLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kind = db.Column(db.String(32), nullable=False)  # accounts/messages/etc
    filename = db.Column(db.String(255))
    summary = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Proxy(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    host = db.Column(db.String(128), nullable=False)
    port = db.Column(db.Integer, nullable=False)
    protocol = db.Column(db.String(16), default="http")  # http/https/socks5
    username = db.Column(db.String(128))
    password = db.Column(db.String(128))
    country = db.Column(db.String(16))
    status = db.Column(db.String(32), default="unknown")  # active/dead/unknown
    usage_count = db.Column(db.Integer, default=0)
    last_check = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ProtocolRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(32), nullable=False)
    platform = db.Column(db.String(32))  # e.g., "WhatsApp"
    protocol_data = db.Column(db.Text)    # 6-segment data
    proxy = db.Column(db.String(128))
    status = db.Column(db.String(32), default="pending")  # pending, in_progress, success, failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class SystemLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    module = db.Column(db.String(32))
    content = db.Column(db.Text)
    level = db.Column(db.String(16), default="info")  # info, warning, error
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Fingerprint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    device_model = db.Column(db.String(64), nullable=False)
    os_version = db.Column(db.String(32))
    app_version = db.Column(db.String(32))
    device_id = db.Column(db.String(128), unique=True)
    status = db.Column(db.String(32), default="active") # active, banned
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
