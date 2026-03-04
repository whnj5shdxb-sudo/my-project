from flask import Blueprint, jsonify, request
from ..models import db, Fingerprint
from ..utils.auth import require_auth, require_role
import random
import uuid

fingerprint_bp = Blueprint("fingerprint", __name__)

@fingerprint_bp.get("/list")
@require_auth
def list_fingerprints():
    page = int(request.args.get("page", 1) or 1)
    size = int(request.args.get("size", 20) or 20)
    device_model = (request.args.get("device_model") or "").strip()
    status = (request.args.get("status") or "").strip()

    q = Fingerprint.query.order_by(Fingerprint.id.desc())
    if device_model:
        q = q.filter(Fingerprint.device_model.contains(device_model))
    if status:
        q = q.filter(Fingerprint.status == status)
        
    total = q.count()
    items = q.offset((page - 1) * size).limit(size).all()
    
    return jsonify({
        "items": [{
            "id": f.id,
            "device_model": f.device_model,
            "os_version": f.os_version,
            "app_version": f.app_version,
            "device_id": f.device_id,
            "status": f.status,
            "created_at": f.created_at.isoformat() if f.created_at else None
        } for f in items],
        "total": total
    })

@fingerprint_bp.post("/generate")
@require_role("admin")
def generate_fingerprints():
    payload = request.get_json(silent=True) or {}
    count = int(payload.get("count", 10))
    
    models = ["iPhone 14 Pro", "iPhone 13", "Galaxy S23", "Pixel 7", "Redmi Note 12"]
    oses = ["iOS 16.5", "iOS 15.4", "Android 13", "Android 12"]
    apps = ["2.23.10.71", "2.23.11.75"]
    
    created = 0
    for _ in range(count):
        db.session.add(Fingerprint(
            device_model=random.choice(models),
            os_version=random.choice(oses),
            app_version=random.choice(apps),
            device_id=str(uuid.uuid4())
        ))
        created += 1
    
    db.session.commit()
    return jsonify({"created": created})

@fingerprint_bp.post("/batch-delete")
@require_role("admin")
def batch_delete():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids", [])
    if not ids:
        return jsonify({"error": "ids required"}), 400
    Fingerprint.query.filter(Fingerprint.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({"deleted": len(ids)})

@fingerprint_bp.post("/batch-ban")
@require_role("admin")
def batch_ban():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids", [])
    if not ids:
        return jsonify({"error": "ids required"}), 400
    Fingerprint.query.filter(Fingerprint.id.in_(ids)).update({"status": "banned"}, synchronize_session=False)
    db.session.commit()
    return jsonify({"updated": len(ids)})
