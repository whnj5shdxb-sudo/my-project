from flask import Blueprint, jsonify, request, Response
from ..models import db, Group, Tag
from ..utils.auth import require_auth, require_role

group_bp = Blueprint("groups", __name__)


@group_bp.get("/")
@require_auth
def list_groups():
    page = int(request.args.get("page", 1) or 1)
    per_page = int(request.args.get("per_page", 20) or 20)
    keyword = (request.args.get("keyword") or "").strip()
    tag_id = request.args.get("tag_id")

    q = Group.query.order_by(Group.id.desc())
    if keyword:
        q = q.filter(Group.name.contains(keyword))
    if tag_id:
        try:
            q = q.filter(Group.tag_id == int(tag_id))
        except Exception:
            pass

    total = q.count()
    items = q.offset((page - 1) * per_page).limit(per_page).all()
    data = []
    for g in items:
        tag = Tag.query.get(g.tag_id) if g.tag_id else None
        data.append(
            {
                "id": g.id,
                "name": g.name,
                "link": g.link,
                "status": g.status,
                "tag": (tag.name if tag else None),
                "created_at": (g.created_at.isoformat() if g.created_at else None),
            }
        )
    return jsonify({"items": data, "total": total})


@group_bp.post("/create")
@require_role("admin")
def create_group():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    link = (payload.get("link") or "").strip() or None
    tag_id = payload.get("tag_id")
    if not name:
        return jsonify({"error": "name required"}), 400
    g = Group(name=name, link=link)
    if tag_id:
        try:
            g.tag_id = int(tag_id)
        except Exception:
            pass
    db.session.add(g)
    db.session.commit()
    return jsonify({"id": g.id, "name": g.name}), 201


@group_bp.get("/export")
@require_role("admin")
def export_groups():
    rows = Group.query.order_by(Group.id.asc()).all()
    lines = ["name,link,status,tag"]
    for g in rows:
        tag = Tag.query.get(g.tag_id) if g.tag_id else None
        lines.append(f"{(g.name or '').replace(',', ' ')},{(g.link or '').replace(',', ' ')},{g.status or ''},{(tag.name if tag else '')}")
    csv_data = "\n".join(lines)
    headers = {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": "attachment; filename=groups.csv",
    }
    return Response(csv_data, headers=headers)

