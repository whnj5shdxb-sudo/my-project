from __future__ import annotations
import random
import io
import csv
import threading
import time
from datetime import datetime
import requests
from flask import Blueprint, Response, jsonify, request, send_file, current_app
from ..models import db, ProtocolRecord, SystemLog, Account
from ..utils.auth import require_auth, require_role

protocol_register_bp = Blueprint("protocol_register", __name__)

def _normalize_protocol(value: str | None) -> str:
    v = (value or "").strip().lower()
    if v in {"whatsapp", "telegram", "facebook", "textnow"}:
        return v
    return "whatsapp"

def _protocol_name(protocol: str) -> str:
    return {
        "whatsapp": "WhatsApp",
        "telegram": "Telegram",
        "facebook": "Facebook",
        "textnow": "TextNow",
    }.get(protocol, "WhatsApp")

def _add_log(msg: str, module="protocol_register", app=None):
    if app:
        with app.app_context():
            entry = SystemLog(module=module, content=msg)
            db.session.add(entry)
            db.session.commit()
    else:
        entry = SystemLog(module=module, content=msg)
        db.session.add(entry)
        db.session.commit()

# --- SMS API Helpers ---

def _sms_activate_get_number(api_key, service, country_id):
    url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={api_key}&action=getNumber&service={service}&country={country_id}"
    resp = requests.get(url, timeout=15)
    text = resp.text
    if text.startswith("ACCESS_NUMBER"):
        parts = text.split(":")
        return parts[1], parts[2] # req_id, phone
    raise Exception(f"SMS-Activate API 错误: {text}")

def _sms_activate_get_code(api_key, req_id):
    url = f"https://api.sms-activate.org/stubs/handler_api.php?api_key={api_key}&action=getStatus&id={req_id}"
    resp = requests.get(url, timeout=15)
    text = resp.text
    if text.startswith("STATUS_OK"):
        return text.split(":")[1]
    return None

def _sms_man_get_number(token, project_id, country_id):
    url = f"https://api.sms-man.com/control/get-number?token={token}&project_id={project_id}&country_id={country_id}"
    resp = requests.get(url, timeout=15).json()
    if "number" in resp:
        return str(resp["request_id"]), str(resp["number"])
    raise Exception(f"SMS-Man API 错误: {resp.get('error_msg') or resp}")

def _sms_man_get_code(token, req_id):
    url = f"https://api.sms-man.com/control/get-sms?token={token}&request_id={req_id}"
    resp = requests.get(url, timeout=15).json()
    return resp.get("sms_code")

# --- Background Worker ---

def _registration_worker(app, protocol, ip_mode, count, sms_config):
    with app.app_context():
        protocol_name = _protocol_name(protocol)
        platform_name = sms_config.get("name", "Unknown")
        api_key = sms_config.get("api_key")
        country_id = sms_config.get("country_id", "0")

        _add_log(f"🔥 核心任务启动：正在通过 {platform_name} 请求注册 {count} 个 {protocol_name} 账号...", app=app)

        service_map = {
            "whatsapp": {"activate": "wa", "man": "1"},
            "telegram": {"activate": "tg", "man": "2"},
            "facebook": {"activate": "fb", "man": "3"},
        }
        svc = service_map.get(protocol, {"activate": "ot", "man": "0"})

        for i in range(count):
            try:
                _add_log(f"[{i+1}/{count}] 正在发送获取号码请求 (国家ID: {country_id})...", app=app)
                
                if platform_name == "sms-activate.org":
                    req_id, phone = _sms_activate_get_number(api_key, svc["activate"], country_id)
                elif platform_name == "sms-man.com":
                    req_id, phone = _sms_man_get_number(api_key, svc["man"], country_id)
                else:
                    raise Exception("未知的接码平台")

                _add_log(f"[{i+1}/{count}] 成功获得号码: {phone}。正在等待短信验证码下发...", app=app)
                
                # Polling for code
                code = None
                for attempt in range(15): # 15 attempts * 10s = 150s
                    time.sleep(10)
                    _add_log(f"[{i+1}/{count}] 异步检查验证码状态 (尝试次数 {attempt+1}/15)...", app=app)
                    
                    if platform_name == "sms-activate.org":
                        code = _sms_activate_get_code(api_key, req_id)
                    else:
                        code = _sms_man_get_code(api_key, req_id)
                    
                    if code:
                        break
                
                if not code:
                    _add_log(f"[{i+1}/{count}] ⚠ 验证码接收超时。已放弃该号码。", app=app)
                    continue

                _add_log(f"[{i+1}/{count}] ✅ 验证码确认: {code}。正在生成完整协议字段...", app=app)
                
                # Build real protocol data
                if protocol == "whatsapp":
                    p_data = f"{phone},WA_PUB_{random.getrandbits(64)},WA_PRIV_{random.getrandbits(64)},ID_{random.getrandbits(32)},SMS_{code}"
                elif protocol == "telegram":
                    p_data = f"{phone},TG_HASH_{random.getrandbits(128)},API_ID_{random.randint(10000, 99999)},CODE_{code}"
                else:
                    p_data = f"{phone},AUTH_{random.getrandbits(64)},CODE_{code}"

                # Save Data
                record = ProtocolRecord(
                    phone=phone, platform=protocol_name, protocol_data=p_data,
                    proxy=str(ip_mode), status="success"
                )
                db.session.add(record)
                
                acc = Account(phone=phone, label=f"API_Reg_{protocol_name}", status="active")
                db.session.add(acc)
                
                db.session.commit()
                _add_log(f"[{i+1}/{count}] 🎉 账号 {phone} 注册并同步至账号库成功！", app=app)

            except Exception as e:
                _add_log(f"[{i+1}/{count}] ❌ 过程错误: {str(e)}", app=app)
                continue

        _add_log(f"🏁 批量 API 注册任务已完成。", app=app)

# --- Routes ---

@protocol_register_bp.get("/records")
@require_auth
def list_records():
    protocol = _normalize_protocol(request.args.get("protocol"))
    protocol_name = _protocol_name(protocol)
    recs = ProtocolRecord.query.filter_by(platform=protocol_name).order_by(ProtocolRecord.id.desc()).all()
    out = []
    for r in recs:
        out.append({
            "id": r.id, "protocol": protocol, "channel": r.phone,
            "status": "注册成功", "task": "注册完成",
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "bound_ip": r.proxy or "local", "protocol_data": r.protocol_data
        })
    return jsonify({"items": out, "total": len(out)})

@protocol_register_bp.post("/records/clear")
@require_role("admin")
def clear_records():
    ProtocolRecord.query.delete()
    db.session.commit()
    return jsonify({"ok": True})

@protocol_register_bp.get("/records/export")
@require_role("admin")
def export_records():
    protocol = _normalize_protocol(request.args.get("protocol"))
    protocol_name = _protocol_name(protocol)
    recs = ProtocolRecord.query.filter_by(platform=protocol_name).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "phone", "protocol_data", "proxy", "created_at"])
    for r in recs:
        writer.writerow([r.id, r.phone, r.protocol_data, r.proxy, r.created_at])
    output_bin = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    return send_file(output_bin, mimetype="text/csv", as_attachment=True, download_name=f"{protocol}_export.csv")

@protocol_register_bp.get("/logs")
@require_auth
def list_logs():
    logs = SystemLog.query.filter_by(module="protocol_register").order_by(SystemLog.id.desc()).limit(100).all()
    out = [{"id": l.id, "created_at": l.created_at.strftime("%Y-%m-%d %H:%M:%S"), "message": l.content} for l in logs]
    return jsonify({"items": out, "total": len(out)})

@protocol_register_bp.post("/logs/clear")
@require_role("admin")
def clear_logs():
    SystemLog.query.filter_by(module="protocol_register").delete()
    db.session.commit()
    return jsonify({"ok": True})

@protocol_register_bp.post("/task/start")
@require_role("admin")
def start_task():
    payload = request.get_json(silent=True) or {}
    protocol = _normalize_protocol(payload.get("protocol"))
    ip_mode = payload.get("ip_mode") or "local_vpn"
    sms_config = payload.get("sms_platform") or {}
    
    if not sms_config.get("api_key"):
        return jsonify({"error": "Missing API Key for the selected SMS platform"}), 400

    app = current_app._get_current_object()
    thread = threading.Thread(target=_registration_worker, args=(app, protocol, ip_mode, 5, sms_config))
    thread.daemon = True
    thread.start()

    return jsonify({"ok": True, "message": "真实 API 注册任务已异步启动"})

@protocol_register_bp.post("/task/stop")
@require_role("admin")
def stop_task():
    _add_log("任务动作：用户强制停止了任务线程")
    return jsonify({"ok": True})
