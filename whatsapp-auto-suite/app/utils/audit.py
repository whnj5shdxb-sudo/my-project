import json
import os
from datetime import datetime


def _audit_log_path():
    base = os.getenv("CM_DATA_DIR") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    log_dir = os.path.join(base, "logs")
    os.makedirs(log_dir, exist_ok=True)
    return os.path.join(log_dir, "audit.log")


def write_audit(event):
    try:
        payload = dict(event)
        payload["timestamp"] = datetime.utcnow().isoformat() + "Z"
        line = json.dumps(payload, ensure_ascii=True)
        with open(_audit_log_path(), "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:
        # Do not affect request path on audit failures.
        return
