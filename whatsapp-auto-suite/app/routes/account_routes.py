from flask import Blueprint, Response, current_app, jsonify, request
from ..models import db, Account, SystemLog
from ..utils.auth import require_auth, require_role
from ..utils.file_handler import save_uploaded_file
from ..models import ImportLog
import csv
import os
import json
import jwt
from datetime import datetime

account_bp = Blueprint("account", __name__)

def _log_op(content: str, level="info"):
    log = SystemLog(module="account_operation", content=content, level=level)
    db.session.add(log)
    db.session.commit()


@account_bp.get("/op-logs")
@require_auth
def list_op_logs():
    logs = SystemLog.query.filter_by(module="account_operation").order_by(SystemLog.id.desc()).all()
    out = []
    for l in logs:
        out.append({
            "id": l.id,
            "content": l.content,
            "level": l.level,
            "created_at": l.created_at.isoformat() if l.created_at else None
        })
    return jsonify({"items": out, "total": len(out)})


@account_bp.get("/")
@require_auth
def list_accounts():
    from ..models import Tag
    page = int(request.args.get("page", 1) or 1)
    per_page = int(request.args.get("per_page", 10) or 10)

    keyword = (request.args.get("account") or "").strip()
    status = (request.args.get("status") or "").strip()
    tag_id = request.args.get("tag")
    is_hold = request.args.get("is_hold")

    q = Account.query.order_by(Account.id.desc())
    if keyword:
        q = q.filter(Account.phone.contains(keyword))
    if status:
        db_status = {"online": "active", "offline": "offline", "banned": "banned"}.get(status, status)
        q = q.filter(Account.status == db_status)
    if tag_id:
        q = q.filter(Account.tag_id == tag_id)
    
    if is_hold is not None:
        val = True if str(is_hold).lower() in ("true", "1") else False
        q = q.filter(Account.is_hold == val)
    else:
        # Default: only show main accounts (not in staging)
        q = q.filter(Account.is_hold == False)

    total = q.count()
    items = q.offset((page - 1) * per_page).limit(per_page).all()

    rows = []
    for a in items:
        # Fetch tag name if it exists
        tag_name = None
        if a.tag_id:
            t = Tag.query.get(a.tag_id)
            tag_name = t.name if t else None
            
        rows.append(
            {
                "id": a.id,
                "protocol": a.phone,
                "phone": a.phone,
                "avatar": a.avatar,
                "tag": tag_name or a.label,
                "tag_id": a.tag_id,
                "windControl": a.wind_control,
                "status": a.status,
                "ipGroup": a.ip_group,
                "version": a.version or "personal",
                "bindCS": a.bind_cs,
                "is_hold": a.is_hold,
                "two_fa": a.two_fa,
                "created_at": (a.created_at.isoformat() if a.created_at else None),
                "last_login": (a.last_login.isoformat() if a.last_login else None),
            }
        )

    stats = {
        "total": Account.query.count(),
        "online": Account.query.filter_by(status="active").count(),
        "offline": Account.query.filter_by(status="offline").count(),
        "banned": Account.query.filter_by(status="banned").count(),
        "keyError": 0,
        "loginFail": 0,
    }

    return jsonify({"items": rows, "total": total, "stats": stats})


@account_bp.post("/batch-set-info")
@require_role("admin")
def batch_set_info():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    
    updates = {}
    if "avatar" in payload: updates["avatar"] = payload["avatar"]
    if "version" in payload: updates["version"] = payload["version"]
    if "bind_cs" in payload: updates["bind_cs"] = payload["bind_cs"]
    
    if updates:
        Account.query.filter(Account.id.in_(ids)).update(updates, synchronize_session=False)
        db.session.commit()
        _log_op(f"批量更新了 {len(ids)} 个账号的个人信息 (头像/版本/客服)")
    return jsonify({"updated": len(ids)})


@account_bp.post("/batch-add-2fa")
@require_role("admin")
def batch_add_2fa():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    two_fa = payload.get("two_fa", "")
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Account.query.filter(Account.id.in_(ids)).update({"two_fa": two_fa}, synchronize_session=False)
    db.session.commit()
    _log_op(f"批量为 {len(ids)} 个账号设置了二次验证密钥")
    return jsonify({"updated": len(ids)})


@account_bp.post("/batch-tag")
@require_role("admin")
def batch_tag():
    from ..models import Tag
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    tag_name = payload.get("tag_name")
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    
    tag = Tag.query.filter_by(name=tag_name).first()
    if not tag:
        tag = Tag(name=tag_name)
        db.session.add(tag)
        db.session.commit()
        
    Account.query.filter(Account.id.in_(ids)).update({"tag_id": tag.id}, synchronize_session=False)
    db.session.commit()
    _log_op(f"批量为 {len(ids)} 个账号绑定了标签: {tag_name}")
    return jsonify({"updated": len(ids)})


@account_bp.post("/batch-hold")
@require_role("admin")
def batch_hold():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    is_hold = payload.get("is_hold", True)
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Account.query.filter(Account.id.in_(ids)).update({"is_hold": is_hold}, synchronize_session=False)
    db.session.commit()
    action = "加入暂存库" if is_hold else "移出暂存库"
    _log_op(f"批量将 {len(ids)} 个账号执行了操作: {action}")
    return jsonify({"updated": len(ids)})


@account_bp.post("/batch-change-ip")
@require_role("admin")
def batch_change_ip():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    ip_group = payload.get("ip_group", "")
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Account.query.filter(Account.id.in_(ids)).update({"ip_group": ip_group}, synchronize_session=False)
    db.session.commit()
    _log_op(f"批量为 {len(ids)} 个账号更换了 IP 分组: {ip_group}")
    return jsonify({"updated": len(ids)})


@account_bp.post("/")
@require_auth
def create_account():
    payload = request.get_json(silent=True) or {}
    phone = payload.get("phone")
    if not phone:
        return jsonify({"error": "phone required"}), 400
    acc = Account(phone=phone, label=payload.get("label"))
    db.session.add(acc)
    db.session.commit()
    return jsonify({"id": acc.id, "phone": acc.phone}), 201


@account_bp.post("/import")
@require_role("admin")
def import_accounts():
    f = request.files.get("file")
    text_data = (request.form.get("text_data") or "").strip()
    tag = (request.form.get("tag") or "").strip() or None
    filename = (f.filename or "").lower() if f else ""

    if not f and not text_data:
        return jsonify({"error": "file or text_data required"}), 400

    path = None
    if f:
        if not (filename.endswith(".csv") or filename.endswith(".txt")):
            return jsonify({"error": "only .csv or .txt supported for now"}), 415
        dest = current_app.config.get("UPLOAD_FOLDER", os.path.join(os.getcwd(), "uploads"))
        path = save_uploaded_file(f, dest)
        if not path:
            return jsonify({"error": "save failed"}), 500

    tag_id = None
    if tag:
        from ..models import Tag
        t_obj = Tag.query.filter_by(name=tag).first()
        if not t_obj:
            t_obj = Tag(name=tag)
            db.session.add(t_obj)
            db.session.commit()
        tag_id = t_obj.id

    added, invalid, duplicates = 0, 0, 0
    success_items = []
    failed_items = []

    existing = {a.phone for a in Account.query.all()}
    seen = set()

    def process_protocol(line: str):
        nonlocal added, invalid, duplicates
        protocol = (line or "").strip()
        if not protocol:
            return
        if protocol in existing or protocol in seen:
            duplicates += 1
            failed_items.append({"protocol": protocol, "reason": "duplicate"})
            return
        
        acc = Account(phone=protocol, status="active", label=tag, tag_id=tag_id)
        db.session.add(acc)
        seen.add(protocol)
        success_items.append({"protocol": protocol})
        added += 1

    if text_data:
        for line in text_data.splitlines():
            process_protocol(line)
    elif filename.endswith(".csv") and path:
        with open(path, "r", encoding="utf-8-sig") as fh:
            reader = csv.reader(fh)
            for row in reader:
                if not row:
                    continue
                process_protocol(row[0])
    elif path:
        with open(path, "r", encoding="utf-8-sig") as fh:
            for line in fh:
                process_protocol(line)

    db.session.commit()

    # Write a lightweight import log for TaskLogView.
    try:
        created_by = "admin@local"
        token = request.headers.get("Authorization") or ""
        if isinstance(token, str) and token.lower().startswith("bearer "):
            token = token[7:].strip()
        if token:
            try:
                payload = jwt.decode(token, os.getenv("SECRET_KEY", "dev"), algorithms=["HS256"])
                created_by = payload.get("username") or created_by
            except Exception:
                pass

        summary = {
            "task_type": "账号导入",
            "created_by": created_by,
            "total": int(added + invalid + duplicates),
            "success": success_items,
            "failed": failed_items,
            "tag": tag,
            "filename": (f.filename if f else None),
            "created_at": datetime.utcnow().isoformat(),
        }
        log = ImportLog(kind="accounts", filename=(f.filename if f else None), summary=json.dumps(summary, ensure_ascii=False))
        db.session.add(log)
        db.session.commit()
    except Exception:
        pass
    return jsonify({"added": added, "invalid": invalid, "duplicates": duplicates})


@account_bp.get("/list")
@require_auth
def list_accounts_alias():
    return list_accounts()


@account_bp.post("/batch-online")
@require_role("admin")
def batch_online():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Account.query.filter(Account.id.in_(ids)).update({"status": "active"}, synchronize_session=False)
    db.session.commit()
    return jsonify({"updated": len(ids)})


@account_bp.post("/batch-offline")
@require_role("admin")
def batch_offline():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Account.query.filter(Account.id.in_(ids)).update({"status": "offline"}, synchronize_session=False)
    db.session.commit()
    return jsonify({"updated": len(ids)})


@account_bp.post("/batch-delete")
@require_role("admin")
def batch_delete():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Account.query.filter(Account.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({"deleted": len(ids)})


@account_bp.post("/batch-unban")
@require_role("admin")
def batch_unban():
    updated = Account.query.filter_by(status="banned").update({"status": "active"}, synchronize_session=False)
    db.session.commit()
    return jsonify({"updated": int(updated or 0)})


@account_bp.get("/export")
@require_role("admin")
def export_accounts():
    rows = Account.query.order_by(Account.id.asc()).all()
    lines = ["phone,label,status"]
    for a in rows:
        lines.append(f"{a.phone},{a.label or ''},{a.status or ''}")
    csv_data = "\n".join(lines)
    headers = {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": "attachment; filename=accounts.csv",
    }
    return Response(csv_data, headers=headers)
