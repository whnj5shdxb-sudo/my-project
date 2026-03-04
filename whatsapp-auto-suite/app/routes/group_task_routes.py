from flask import Blueprint, jsonify, request, Response
from ..models import db, GroupTask
from ..utils.auth import require_auth, require_role

group_task_bp = Blueprint("group_task", __name__)


@group_task_bp.get("/")
@require_auth
def list_tasks():
    page = int(request.args.get("page", 1) or 1)
    per_page = request.args.get("per_page") or request.args.get("size") or 20
    per_page = int(per_page or 20)

    task_id = (request.args.get("id") or "").strip()
    title = (request.args.get("title") or request.args.get("name") or "").strip()
    status = (request.args.get("status") or "").strip()

    q = GroupTask.query.order_by(GroupTask.id.desc())
    if task_id:
        try:
            q = q.filter(GroupTask.id == int(task_id))
        except Exception:
            pass
    if title:
        q = q.filter(GroupTask.name.contains(title))
    if status:
        q = q.filter(GroupTask.status == status)

    total = q.count()
    rows = q.offset((page - 1) * per_page).limit(per_page).all()
    items = []
    for t in rows:
        items.append(
            {
                "id": t.id,
                "name": t.name,
                "title": t.name,  # frontend uses `title`
                "status": t.status,
                "created_at": (t.created_at.isoformat() if t.created_at else None),
            }
        )
    return jsonify({"items": items, "total": total})


@group_task_bp.post("/")
@require_role("admin")
def create_task():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or payload.get("title") or "").strip()
    if not name:
        return jsonify({"error": "name required"}), 400
    task = GroupTask(name=name, status=(payload.get("status") or "pending"))
    db.session.add(task)
    db.session.commit()
    return jsonify({"id": task.id, "name": task.name, "title": task.name, "status": task.status}), 201


@group_task_bp.post("/run")
@require_role("admin")
def run_task():
    from ..models import Account, SystemLog
    payload = request.get_json(silent=True) or {}
    task_id = payload.get("task_id")
    if not task_id:
        return jsonify({"error": "task_id required"}), 400
    task = GroupTask.query.get(task_id)
    if not task:
        return jsonify({"error": "task not found"}), 404

    # Check if there are any active accounts in the database
    active_count = Account.query.filter_by(status="active").count()
    if active_count == 0:
        db.session.add(SystemLog(module="group_task", content=f"任务 {task_id} 启动失败：账号库中无在线账号", level="warning"))
        db.session.commit()
        return jsonify({"error": "No active accounts found. Please import or login accounts first."}), 400

    task.status = "running"
    log = SystemLog(module="group_task", content=f"启动拉群任务: {task.name}，分配在线账号数: {active_count}")
    db.session.add(log)
    db.session.commit()
    return jsonify({"id": task.id, "status": task.status, "message": f"Task started with {active_count} accounts"})


@group_task_bp.get("/export")
@require_role("admin")
def export_tasks():
    rows = GroupTask.query.order_by(GroupTask.id.asc()).all()
    lines = ["id,title,status,created_at"]
    for t in rows:
        created = t.created_at.isoformat() if t.created_at else ""
        title = (t.name or "").replace(",", " ")
        lines.append(f"{t.id},{title},{t.status or ''},{created}")
    csv_data = "\n".join(lines)
    headers = {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": "attachment; filename=group_tasks.csv",
    }
    return Response(csv_data, headers=headers)
