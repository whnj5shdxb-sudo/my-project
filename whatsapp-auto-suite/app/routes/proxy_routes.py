from __future__ import annotations

from datetime import datetime
from urllib.parse import urlparse

from flask import Blueprint, Response, jsonify, request

from ..models import Proxy, db
from ..utils.auth import require_auth, require_role

proxy_bp = Blueprint("proxies", __name__)


def _to_item(p: Proxy) -> dict:
    return {
        "id": p.id,
        "host": p.host,
        "port": p.port,
        "protocol": p.protocol,
        "username": p.username,
        # Never return password to the client.
        "country": p.country,
        "status": p.status,
        "usage_count": p.usage_count or 0,
        "last_check": (p.last_check.isoformat() if p.last_check else None),
        "created_at": (p.created_at.isoformat() if p.created_at else None),
    }


def _parse_proxy_line(line: str) -> dict | None:
    s = (line or "").strip()
    if not s or s.startswith("#"):
        return None

    # Allow "server:host:port:user:pass" style (ignore the first token).
    if "://" not in s and s.count(":") >= 4:
        parts = s.split(":")
        if len(parts) == 5:
            # Example: server:13.52.79.34:59059:user:pass
            _, host, port_s, username, password = parts
            try:
                port = int(port_s.strip())
            except Exception:
                return None
            return {
                "protocol": "socks5",
                "host": host.strip(),
                "port": port,
                "username": (username.strip() or None),
                "password": (password.strip() or None),
            }

    # Format A/B: ip:port or ip:port:user:pass
    if "://" not in s:
        parts = s.split(":")
        if len(parts) not in (2, 4):
            return None
        host = parts[0].strip()
        try:
            port = int(parts[1].strip())
        except Exception:
            return None
        username = parts[2].strip() if len(parts) == 4 else None
        password = parts[3].strip() if len(parts) == 4 else None
        return {
            "protocol": "http",
            "host": host,
            "port": port,
            "username": username or None,
            "password": password or None,
        }

    # Format C/D: protocol://username:password@ip:port OR protocol://ip:port
    u = urlparse(s)
    if not u.hostname or not u.port:
        return None
    proto = (u.scheme or "http").lower()
    if proto not in ("http", "https", "socks5"):
        proto = "http"
    return {
        "protocol": proto,
        "host": u.hostname,
        "port": int(u.port),
        "username": (u.username or None),
        "password": (u.password or None),
    }


@proxy_bp.get("/")
@require_auth
def list_root():
    # Keep a simple root list for convenience.
    rows = Proxy.query.order_by(Proxy.id.desc()).all()
    return jsonify([_to_item(p) for p in rows])


@proxy_bp.get("/list")
@require_auth
def list_proxies():
    page = int(request.args.get("page", 1) or 1)
    per_page = request.args.get("per_page") or request.args.get("size") or 20
    per_page = int(per_page or 20)
    search = (request.args.get("search") or request.args.get("keyword") or "").strip()

    q = Proxy.query.order_by(Proxy.id.desc())
    if search:
        q = q.filter((Proxy.host.contains(search)) | (Proxy.country.contains(search)))

    total = q.count()
    rows = q.offset((page - 1) * per_page).limit(per_page).all()
    return jsonify({"items": [_to_item(p) for p in rows], "total": total})


@proxy_bp.post("/")
@require_role("admin")
def create_proxy():
    payload = request.get_json(silent=True) or {}
    host = (payload.get("host") or "").strip()
    port = payload.get("port")
    if not host or not port:
        return jsonify({"error": "host and port required"}), 400
    try:
        port = int(port)
    except Exception:
        return jsonify({"error": "invalid port"}), 400

    p = Proxy(
        host=host,
        port=port,
        protocol=((payload.get("protocol") or "http").lower()),
        username=(payload.get("username") or None),
        password=(payload.get("password") or None),
        country=(payload.get("country") or None),
        status=(payload.get("status") or "unknown"),
    )
    db.session.add(p)
    db.session.commit()
    return jsonify(_to_item(p)), 201


@proxy_bp.put("/<int:proxy_id>")
@require_role("admin")
def update_proxy(proxy_id: int):
    p = Proxy.query.get(proxy_id)
    if not p:
        return jsonify({"error": "not found"}), 404
    payload = request.get_json(silent=True) or {}
    for k in ("host", "protocol", "username", "password", "country", "status"):
        if k in payload:
            v = payload.get(k)
            setattr(p, k, (v.strip() if isinstance(v, str) else v))
    if "port" in payload:
        try:
            p.port = int(payload.get("port"))
        except Exception:
            return jsonify({"error": "invalid port"}), 400
    db.session.commit()
    return jsonify(_to_item(p))


@proxy_bp.delete("/<int:proxy_id>")
@require_role("admin")
def delete_proxy(proxy_id: int):
    p = Proxy.query.get(proxy_id)
    if not p:
        return jsonify({"error": "not found"}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({"deleted": 1})


@proxy_bp.post("/batch-delete")
@require_role("admin")
def batch_delete():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    Proxy.query.filter(Proxy.id.in_(ids)).delete(synchronize_session=False)
    db.session.commit()
    return jsonify({"deleted": len(ids)})


@proxy_bp.post("/import")
@require_role("admin")
def import_proxies():
    payload = request.get_json(silent=True) or {}
    text = (payload.get("text_data") or payload.get("text") or "").strip()
    if not text:
        return jsonify({"error": "text_data required"}), 400

    imported = 0
    skipped = 0
    errors: list[dict] = []

    for raw in text.splitlines():
        parsed = _parse_proxy_line(raw)
        if not parsed:
            if raw.strip():
                errors.append({"line": raw.strip(), "error": "invalid format"})
            continue
        exists = (
            Proxy.query.filter_by(
                host=parsed["host"], port=parsed["port"], protocol=parsed["protocol"]
            ).first()
            is not None
        )
        if exists:
            skipped += 1
            continue
        p = Proxy(
            host=parsed["host"],
            port=parsed["port"],
            protocol=parsed["protocol"],
            username=parsed.get("username"),
            password=parsed.get("password"),
            status="unknown",
        )
        db.session.add(p)
        imported += 1

    db.session.commit()
    return jsonify({"imported": imported, "skipped": skipped, "errors": errors})


@proxy_bp.post("/check")
@require_role("admin")
def check_proxy():
    payload = request.get_json(silent=True) or {}
    proxy_id = payload.get("id") or payload.get("proxy_id")
    if not proxy_id:
        return jsonify({"error": "id required"}), 400
    p = Proxy.query.get(proxy_id)
    if not p:
        return jsonify({"error": "not found"}), 404
    # Lightweight dev behavior: mark as active and update timestamp.
    p.status = "active"
    p.last_check = datetime.utcnow()
    db.session.commit()
    return jsonify(_to_item(p))


@proxy_bp.post("/check-batch")
@require_role("admin")
def check_batch():
    payload = request.get_json(silent=True) or {}
    ids = payload.get("ids") or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids required"}), 400
    now = datetime.utcnow()
    rows = Proxy.query.filter(Proxy.id.in_(ids)).all()
    for p in rows:
        p.status = "active"
        p.last_check = now
    db.session.commit()
    return jsonify({"checked": len(rows)})


@proxy_bp.get("/export")
@require_role("admin")
def export_proxies():
    rows = Proxy.query.order_by(Proxy.id.asc()).all()
    lines = ["host,port,protocol,username,country,status,last_check"]
    for p in rows:
        host = (p.host or "").replace(",", " ")
        username = (p.username or "").replace(",", " ")
        country = (p.country or "").replace(",", " ")
        last_check = p.last_check.isoformat() if p.last_check else ""
        lines.append(
            f"{host},{p.port or ''},{p.protocol or ''},{username},{country},{p.status or ''},{last_check}"
        )
    csv_data = "\n".join(lines)
    headers = {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": "attachment; filename=proxies.csv",
    }
    return Response(csv_data, headers=headers)
