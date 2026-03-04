from __future__ import annotations

from datetime import datetime

from .models import db


class EkycTask(db.Model):
    __tablename__ = "ekyc_task"

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.String(64), unique=True, nullable=False)
    user_id = db.Column(db.String(128), nullable=False)
    status = db.Column(db.String(32), default="pending")
    total = db.Column(db.Integer, default=0)
    success = db.Column(db.Integer, default=0)
    failure = db.Column(db.Integer, default=0)
    result_url = db.Column(db.String(1024))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

