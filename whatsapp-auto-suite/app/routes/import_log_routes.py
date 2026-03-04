import json

from flask import Blueprint, Response, jsonify, request
from ..models import ImportLog
from ..utils.auth import require_auth, require_role

import_log_bp = Blueprint("import_logs", __name__)


def _parse_summary(summary: str | None) -> dict:
    if not summary:
        return {}
    s = summary.strip()
    if not s:
        return {}
    if s.startswith("{") and s.endswith("}"):
        try:
            return json.loads(s)
        except Exception:
            return {}
    return {}


@import_log_bp.get("/list")
@require_auth
def list_import_logs():
    logs = ImportLog.query.order_by(ImportLog.id.desc()).all()
    items = []
    for l in logs:
        meta = _parse_summary(l.summary)
        task_type = meta.get("task_type")
        if not task_type:
            task_type = "账号导入" if l.kind == "accounts" else ("群组任务" if l.kind in ("groups", "group_tasks") else l.kind)
        created_by = meta.get("created_by") or "admin@local"
        success_list = meta.get("success") or []
        failed_list = meta.get("failed") or []
        total = meta.get("total")
        if total is None:
            # best-effort fallback for old logs like "added=.."
            total = len(success_list) + len(failed_list)
        items.append(
            {
                "id": l.id,
                "kind": l.kind,
                "task_type": task_type,
                "created_by": created_by,
                "total": int(total or 0),
                "success": int(len(success_list) if isinstance(success_list, list) else 0),
                "failed": int(len(failed_list) if isinstance(failed_list, list) else 0),
                "filename": l.filename,
                "summary": l.summary,
                "created_at": (l.created_at.isoformat() if l.created_at else None),
            }
        )
    return jsonify({"items": items, "total": len(items)})


@import_log_bp.get("/<int:log_id>/details")
@require_auth
def import_log_details(log_id: int):
    l = ImportLog.query.get(log_id)
    if not l:
        return jsonify({"error": "not found"}), 404
    meta = _parse_summary(l.summary)
    return jsonify(
        {
            "id": l.id,
            "success": meta.get("success") or [],
            "failed": meta.get("failed") or [],
        }
    )


@import_log_bp.get("/<int:log_id>/export")
@require_role("admin")
def export_import_log(log_id: int):
    l = ImportLog.query.get(log_id)
    if not l:
        return jsonify({"error": "not found"}), 404
    meta = _parse_summary(l.summary)
    export_type = (request.args.get("type") or "all").strip().lower()

    success = meta.get("success") or []
    failed = meta.get("failed") or []

    lines = []
    if export_type == "success":
        src = success
    elif export_type == "failed":
        src = failed
    else:
        src = list(success) + list(failed)

    for item in src:
        if isinstance(item, dict):
            proto = item.get("protocol") or item.get("phone") or item.get("name") or ""
            reason = item.get("reason")
            if export_type == "failed" and reason:
                lines.append(f"{proto}\t{reason}")
            else:
                lines.append(str(proto))
        else:
            lines.append(str(item))

    content = "\n".join([l for l in lines if l is not None])
    filename = f"import_log_{log_id}_{export_type}.txt"
    headers = {
        "Content-Type": "text/plain; charset=utf-8",
        "Content-Disposition": f"attachment; filename={filename}",
    }
    return Response(content, headers=headers)


@import_log_bp.delete("/<int:log_id>")
@require_role("admin")
def delete_import_log(log_id: int):
    l = ImportLog.query.get(log_id)
    if not l:
        return jsonify({"error": "not found"}), 404
    from ..models import db

    db.session.delete(l)
    db.session.commit()
    return jsonify({"deleted": True})
