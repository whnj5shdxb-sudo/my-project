from __future__ import annotations

import io
import os
import zipfile
from datetime import datetime

import requests
from flask import Blueprint, Response, jsonify, request

from ..models import db
from ..models_ekyc import EkycTask
from ..utils.auth import require_role

ekyc_bp = Blueprint("ekyc", __name__)

EKYC_BASE = os.getenv("EKYCPRO_BASE_URL", "https://api.ekycpro.com").rstrip("/")
EKYC_API_KEY = os.getenv("EKYCPRO_API_KEY", "").strip()
EKYC_VARIANT = (os.getenv("EKYCPRO_API_VARIANT", "v1") or "v1").strip().lower()  # v1|deep


def _require_key():
    if not EKYC_API_KEY:
        return jsonify({"error": "EKYCPRO_API_KEY not set"}), 500
    return None


def _hdrs():
    return {"X-API-Key": EKYC_API_KEY}


def _normalize_user_id(user_id: str | None) -> str:
    user_id = (user_id or "").strip()
    return user_id or "local"


def _resolve_mode(task_type: str) -> str:
    t = (task_type or "").strip().lower().strip('"')
    if t == "fb_simple":
        return "fb_simple"
    if t == "ins_simple":
        return "ins_simple"
    # Telegram checker is a v1 task_type ("tg"), even when global variant is deep.
    if t in {"tg", "tg_activate"}:
        return "v1"
    return "deep" if EKYC_VARIANT == "deep" else "v1"


@ekyc_bp.post("/tasks")
@require_role("admin")
def create_task():
    missing = _require_key()
    if missing:
        return missing

    # Accept multipart file upload or text data.
    # - v1 API: POST /v1/tasks with form: file + task_type="ws"
    # - deep API: POST /wa/api/deep/tasks with form: user_id + file
    user_id = _normalize_user_id(request.form.get("user_id") or request.args.get("user_id"))
    task_type = (request.form.get("task_type") or request.args.get("task_type") or "ws").strip().strip('"')
    mode = _resolve_mode(task_type)
    f = request.files.get("file")
    text_data = (request.form.get("text_data") or "").strip()
    if not f and not text_data:
        return jsonify({"error": "file or text_data required"}), 400

    files = None
    data = {}
    if mode == "deep":
        data["user_id"] = user_id
    elif mode in {"fb_simple", "ins_simple"}:
        data["user_id"] = user_id
    else:
        data["task_type"] = task_type or "ws"
    if f:
        files = {"file": (f.filename or "input.txt", f.stream, "text/plain")}
    else:
        # Build an in-memory file compatible with the upstream API.
        bio = io.BytesIO(text_data.encode("utf-8"))
        files = {"file": ("input.txt", bio, "text/plain")}

    if mode == "deep":
        url = f"{EKYC_BASE}/wa/api/deep/tasks"
    elif mode == "fb_simple":
        url = f"{EKYC_BASE}/fb/api/simple/tasks"
    elif mode == "ins_simple":
        url = f"{EKYC_BASE}/ins/api/simple/tasks"
    else:
        url = f"{EKYC_BASE}/v1/tasks"
    try:
        resp = requests.post(url, headers=_hdrs(), data=data, files=files, timeout=60)
    except Exception as e:
        return jsonify({"error": f"upstream request failed: {e}"}), 502

    if resp.status_code != 200:
        return jsonify({"error": "upstream error", "status_code": resp.status_code, "body": resp.text[:2000]}), 502

    payload = resp.json()
    task_id = payload.get("task_id")
    if not task_id:
        return jsonify({"error": "invalid upstream response"}), 502

    # Persist minimal task metadata for polling / download.
    t = EkycTask.query.filter_by(task_id=task_id).first()
    if not t:
        t = EkycTask(task_id=task_id, user_id=user_id)
        db.session.add(t)
    t.status = payload.get("status") or t.status
    t.total = int(payload.get("total") or 0)
    t.success = int(payload.get("success") or 0)
    t.failure = int(payload.get("failure") or 0)
    t.result_url = payload.get("result_url") or None
    t.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(payload)


@ekyc_bp.get("/tasks/<task_id>")
@require_role("admin")
def get_task(task_id: str):
    missing = _require_key()
    if missing:
        return missing

    task_type = (request.args.get("task_type") or "").strip().strip('"')
    mode = _resolve_mode(task_type)

    try:
        if mode == "deep":
            user_id = _normalize_user_id(request.args.get("user_id"))
            url = f"{EKYC_BASE}/wa/api/deep/tasks/{task_id}"
            resp = requests.get(url, headers=_hdrs(), params={"user_id": user_id}, timeout=30)
        elif mode == "fb_simple":
            user_id = _normalize_user_id(request.args.get("user_id"))
            url = f"{EKYC_BASE}/fb/api/simple/tasks/{task_id}"
            resp = requests.get(url, headers=_hdrs(), params={"user_id": user_id}, timeout=30)
        elif mode == "ins_simple":
            user_id = _normalize_user_id(request.args.get("user_id"))
            url = f"{EKYC_BASE}/ins/api/simple/tasks/{task_id}"
            resp = requests.get(url, headers=_hdrs(), params={"user_id": user_id}, timeout=30)
        else:
            # v1 API: POST /v1/gettasks with form task_id="..."
            user_id = _normalize_user_id(request.args.get("user_id"))
            url = f"{EKYC_BASE}/v1/gettasks"
            resp = requests.post(url, headers=_hdrs(), data={"task_id": task_id}, timeout=30)
    except Exception as e:
        return jsonify({"error": f"upstream request failed: {e}"}), 502

    if resp.status_code != 200:
        return jsonify({"error": "upstream error", "status_code": resp.status_code, "body": resp.text[:2000]}), 502

    payload = resp.json()
    t = EkycTask.query.filter_by(task_id=task_id).first()
    if not t:
        t = EkycTask(task_id=task_id, user_id=user_id)
        db.session.add(t)
    t.user_id = payload.get("user_id") or t.user_id
    t.status = payload.get("status") or t.status
    t.total = int(payload.get("total") or 0)
    t.success = int(payload.get("success") or 0)
    t.failure = int(payload.get("failure") or 0)
    t.result_url = payload.get("result_url") or t.result_url
    t.updated_at = datetime.utcnow()
    db.session.commit()

    return jsonify(payload)


@ekyc_bp.get("/tasks/<task_id>/download")
@require_role("admin")
def download_result(task_id: str):
    missing = _require_key()
    if missing:
        return missing

    t = EkycTask.query.filter_by(task_id=task_id).first()
    if not t or not t.result_url:
        return jsonify({"error": "result_url not available"}), 404

    try:
        upstream = requests.get(t.result_url, stream=True, timeout=60)
    except Exception as e:
        return jsonify({"error": f"download failed: {e}"}), 502

    if upstream.status_code != 200:
        return jsonify({"error": "download failed", "status_code": upstream.status_code}), 502

    content_type = (upstream.headers.get("content-type") or "").lower()
    # If it's a zip (ws_active task often returns zip), optionally extract a single file for UI parsing.
    extract = str(request.args.get("extract") or "1").strip().lower() not in ("0", "false", "no")
    is_zip = ("zip" in content_type) or (t.result_url.lower().split("?", 1)[0].endswith(".zip"))

    if extract and is_zip:
        try:
            raw = upstream.content  # result zips are usually small enough for in-memory extraction
            zf = zipfile.ZipFile(io.BytesIO(raw))
            names = [n for n in zf.namelist() if not n.endswith("/") and not n.startswith("__MACOSX/")]
            # Prefer spreadsheet formats, then csv/txt.
            def pick(ext: str):
                for n in names:
                    if n.lower().endswith(ext):
                        return n
                return None

            chosen = pick(".xlsx") or pick(".xls") or pick(".csv") or pick(".txt")
            if chosen:
                data = zf.read(chosen)
                filename = os.path.basename(chosen) or f"ekyc_result_{task_id}"
                guessed_type = "application/octet-stream"
                if filename.lower().endswith(".xlsx"):
                    guessed_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                elif filename.lower().endswith(".xls"):
                    guessed_type = "application/vnd.ms-excel"
                elif filename.lower().endswith(".csv"):
                    guessed_type = "text/csv; charset=utf-8"
                elif filename.lower().endswith(".txt"):
                    guessed_type = "text/plain; charset=utf-8"
                headers = {
                    "Content-Type": guessed_type,
                    "Content-Disposition": f"attachment; filename={filename}",
                }
                return Response(data, headers=headers)
        except Exception:
            # Fall back to streaming the zip.
            pass

    def gen():
        for chunk in upstream.iter_content(chunk_size=1024 * 128):
            if chunk:
                yield chunk

    # Stream the original download (xlsx/zip/etc).
    guessed_name = f"ekyc_result_{task_id}"
    if is_zip:
        guessed_name += ".zip"
    else:
        guessed_name += ".xlsx"
    headers = {
        "Content-Type": upstream.headers.get("content-type") or "application/octet-stream",
        "Content-Disposition": f"attachment; filename={guessed_name}",
    }
    return Response(gen(), headers=headers)
