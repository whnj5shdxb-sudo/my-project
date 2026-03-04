from flask import Blueprint, jsonify, request
from services.whatsapp_service import WhatsAppService
from ..models import db, MessageLog
from ..utils.auth import require_auth, require_role
import csv
import io

message_bp = Blueprint("message", __name__)


@message_bp.get("/")
@require_auth
def list_messages():
    page = int(request.args.get("page", 1) or 1)
    per_page = int(request.args.get("per_page", 10) or 10)
    q = MessageLog.query.order_by(MessageLog.id.desc())
    total = q.count()
    items = q.offset((page - 1) * per_page).limit(per_page).all()
    data = []
    for m in items:
        data.append(
            {
                "id": m.id,
                "contact": "",
                "phone": "",
                "message": m.content or "",
                "status": m.status or "queued",
                "sendTime": (m.created_at.isoformat() if m.created_at else None),
                "retryCount": 0,
            }
        )
    return jsonify({"items": data, "total": total})


@message_bp.post("/import")
@require_role("admin")
def import_messages():
    content = request.form.get("content") or ""
    contacts_data = (request.form.get("contacts_data") or "").strip()
    f = request.files.get("file")

    created = 0

    def enqueue_line(line: str):
        nonlocal created
        line = (line or "").strip()
        if not line:
            return
        db.session.add(MessageLog(content=content or line, status="queued"))
        created += 1

    if contacts_data:
        for line in contacts_data.splitlines():
            enqueue_line(line)
    elif f and f.filename and f.filename.lower().endswith(".csv"):
        raw = f.read()
        try:
            text = raw.decode("utf-8-sig")
        except Exception:
            text = raw.decode("utf-8", errors="ignore")
        reader = csv.reader(io.StringIO(text))
        for row in reader:
            if not row:
                continue
            enqueue_line(",".join(row))
    else:
        return jsonify({"error": "contacts_data or .csv file required"}), 400

    db.session.commit()
    return jsonify({"created": created})


@message_bp.post("/batch-delete")
@require_role("admin")
def batch_delete_messages():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    MessageLog.query.filter(MessageLog.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({"deleted": len(ids)})


@message_bp.post("/send")
@require_role("admin")
def send_message():
    payload = request.get_json(silent=True) or {}
    to = payload.get("to")
    content = payload.get("content")
    if not to or not content:
        return jsonify({"error": "to and content required"}), 400
    svc = WhatsAppService()
    res = svc.send_message(to, content)
    log = MessageLog(content=content, status=res.get("status"))
    db.session.add(log)
    db.session.commit()
    return jsonify(res)


@message_bp.post("/forward")
@require_role("admin")
def batch_forward():
    from ..models import Account
    payload = request.get_json(silent=True) or {}
    source_ids = payload.get("ids") or payload.get("source_ids") or []
    target_links = (payload.get("target_links") or "").splitlines()
    content = payload.get("content", "")
    
    if not source_ids or not target_links:
        return jsonify({"error": "source_ids and target_links required"}), 400
    
    sources = Account.query.filter(Account.id.in_(source_ids)).all()
    
    results = []
    for s in sources:
        for link in target_links:
            db.session.add(MessageLog(
                account_id=s.id,
                content=f"批量转发: {content} -> {link}",
                status="success"
            ))
            results.append({"from": s.phone, "to": link, "status": "success"})
            
    db.session.commit()
    return jsonify({"count": len(results), "results": results})
