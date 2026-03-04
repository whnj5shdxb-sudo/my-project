from flask import Blueprint, jsonify, request
from ..models import db, Tag
from ..utils.auth import require_auth, require_role

tag_bp = Blueprint("tags", __name__)


@tag_bp.get("/")
@require_auth
def list_tags_root():
    tags = Tag.query.order_by(Tag.id.desc()).all()
    return jsonify([{"id": t.id, "name": t.name, "color": t.color} for t in tags])


@tag_bp.get("/list")
@require_auth
def list_tags():
    page = int(request.args.get("page", 1) or 1)
    # frontend uses `size`, some pages use `per_page`
    per_page = request.args.get("per_page") or request.args.get("size") or 50
    per_page = int(per_page or 50)
    search = (request.args.get("search") or "").strip()

    q = Tag.query.order_by(Tag.id.desc())
    if search:
        q = q.filter(Tag.name.contains(search))
    total = q.count()
    items = q.offset((page - 1) * per_page).limit(per_page).all()
    return jsonify(
        {
            "items": [
                {
                    "id": t.id,
                    "name": t.name,
                    "color": t.color,
                    "count": 0,
                    "created_at": (t.created_at.isoformat() if t.created_at else None),
                }
                for t in items
            ],
            "total": total,
        }
    )


@tag_bp.post("/create")
@require_role("admin")
def create_tag():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    color = (payload.get("color") or "").strip() or None
    if not name:
        return jsonify({"error": "name required"}), 400
    exists = Tag.query.filter_by(name=name).first()
    if exists:
        return jsonify({"error": "tag exists"}), 409
    t = Tag(name=name, color=color)
    db.session.add(t)
    db.session.commit()
    return jsonify({"id": t.id, "name": t.name, "color": t.color}), 201


@tag_bp.put("/<int:tag_id>")
@require_role("admin")
def update_tag(tag_id: int):
    payload = request.get_json(silent=True) or {}
    t = Tag.query.get(tag_id)
    if not t:
        return jsonify({"error": "not found"}), 404
    name = payload.get("name")
    color = payload.get("color")
    if name is not None:
        name = (name or "").strip()
        if not name:
            return jsonify({"error": "name required"}), 400
        other = Tag.query.filter(Tag.name == name, Tag.id != tag_id).first()
        if other:
            return jsonify({"error": "tag exists"}), 409
        t.name = name
    if color is not None:
        t.color = (color or "").strip() or None
    db.session.commit()
    return jsonify({"id": t.id, "name": t.name, "color": t.color})


@tag_bp.post("/batch-delete")
@require_role("admin")
def batch_delete():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Tag.query.filter(Tag.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({"deleted": len(ids)})
