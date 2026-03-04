from flask import Blueprint, jsonify, request
from ..models import db, Community
from ..utils.auth import require_auth, require_role

community_bp = Blueprint("communities", __name__)


@community_bp.get("/")
@require_auth
def list_communities():
    items = Community.query.order_by(Community.id.desc()).all()
    data = []
    for c in items:
        data.append(
            {
                "id": c.id,
                "name": c.name,
                # Frontend expects `link` for the jump URL. We don't have a separate
                # field yet, so reuse name (which is often the invite link).
                "link": c.name,
                "status": c.status,
                "created_at": (c.created_at.isoformat() if c.created_at else None),
                "member_count": 0,
                "owner_phone": None,
            }
        )
    return jsonify({"items": data, "total": len(data)})


@community_bp.post("/")
@require_role("admin")
def create_community():
    payload = request.get_json(silent=True) or {}
    # Frontend uses `link` as the primary input; accept either `name` or `link`.
    name = (payload.get("name") or payload.get("link") or "").strip()
    if not name:
        return jsonify({"error": "name required"}), 400
    c = Community(name=name, status="pending")
    db.session.add(c)
    db.session.commit()
    return jsonify({"id": c.id, "name": c.name, "status": c.status}), 201


@community_bp.post("/<int:community_id>/audit")
@require_role("admin")
def audit_community(community_id: int):
    c = Community.query.get(community_id)
    if not c:
        return jsonify({"error": "not found"}), 404
    payload = request.get_json(silent=True) or {}
    status = (payload.get("status") or "approved").strip()
    if status not in ("approved", "rejected", "pending"):
        return jsonify({"error": "invalid status"}), 400
    c.status = status
    db.session.commit()
    return jsonify({"id": c.id, "status": c.status})
