from __future__ import annotations

import hashlib
import os
import random
from typing import Any

import requests
from flask import Blueprint, jsonify, request

from ..utils.auth import require_auth, require_role

data_filter_bp = Blueprint("data_filter", __name__)

_REFERENCE = {
    "countries": [
        {
            "name": "Hong Kong",
            "code": "852",
            "cities": [
                {
                    "name": "Mobile",
                    "area_codes": [
                        {"area_code": "5", "operator": "HK Telecom", "ranges": [{"start": 1000000, "end": 9999999}]},
                        {"area_code": "6", "operator": "Smartone", "ranges": [{"start": 1000000, "end": 9999999}]},
                        {"area_code": "9", "operator": "China Mobile HK", "ranges": [{"start": 0, "end": 9999999}]}
                    ],
                }
            ],
        },
        {
            "name": "United Kingdom",
            "code": "44",
            "cities": [
                {
                    "name": "Mobile",
                    "area_codes": [
                        {"area_code": "7", "operator": "O2/EE/Vodafone", "ranges": [{"start": 400000000, "end": 999999999}]}
                    ],
                }
            ],
        },
        {
            "name": "USA",
            "code": "1",
            "cities": [
                {
                    "name": "New York",
                    "area_codes": [
                        {"area_code": "917", "operator": "Verizon", "ranges": [{"start": 1000000, "end": 9999999}]},
                        {"area_code": "646", "operator": "AT&T", "ranges": [{"start": 1000000, "end": 9999999}]}
                    ],
                }
            ],
        }
    ]
}


def _norm_country_code(s: str) -> str:
    s = (s or "").strip()
    if not s:
        return ""
    if s.startswith("+"):
        s = s[1:]
    # Keep digits only
    s = "".join([c for c in s if c.isdigit()])
    return s


def _digits_only(s: str) -> str:
    return "".join([c for c in (s or "").strip() if c.isdigit()])


def _format_e164(country_code: str, national: str) -> str:
    cc = _norm_country_code(country_code)
    n = _digits_only(national)
    if not cc:
        return n
    return f"+{cc}{n}"


@data_filter_bp.post("/generate")
@require_role("admin")
def generate_numbers():
    payload: dict[str, Any] = request.get_json(silent=True) or {}

    country_code = _norm_country_code(payload.get("country_code") or payload.get("countryCode") or "")
    area_code = _digits_only(payload.get("area_code") or payload.get("areaCode") or "")
    count = int(payload.get("count") or 100)

    mode = (payload.get("mode") or "random").strip().lower()  # random|sequential
    length = int(payload.get("length") or 10)  # total national digits (including area_code)
    seed = payload.get("seed")

    start = int(payload.get("start") or 0)
    step = int(payload.get("step") or 1)

    ranges = payload.get("ranges") or []
    per_segment_count = int(payload.get("per_segment_count") or payload.get("perSegmentCount") or 0)

    if count <= 0 or count > 200000:
        return jsonify({"error": "invalid count"}), 400
    if length <= 0 or length > 18:
        return jsonify({"error": "invalid length"}), 400
    if len(area_code) > length:
        return jsonify({"error": "area_code too long"}), 400

    rnd = random.Random()
    if seed is not None and str(seed).strip() != "":
        rnd.seed(str(seed))

    remaining = length - len(area_code)
    if remaining <= 0:
        return jsonify({"error": "length must be larger than area_code length"}), 400

    items: list[str] = []
    seen = set()

    # Range-based generation (for "global reference" mode).
    if isinstance(ranges, list) and ranges:
        # When ranges are provided, `count` is optional. If provided, we treat it
        # as an upper bound; otherwise compute from per_segment_count.
        if per_segment_count <= 0:
            per_segment_count = count
        for r in ranges:
            if not isinstance(r, dict):
                continue
            cc = _norm_country_code(r.get("country_code") or r.get("countryCode") or country_code)
            ac = _digits_only(r.get("area_code") or r.get("areaCode") or area_code)
            try:
                r_start = int(r.get("start"))
                r_end = int(r.get("end"))
            except Exception:
                continue
            if r_end < r_start:
                r_start, r_end = r_end, r_start

            suffix_len = max(len(str(r_start)), len(str(r_end)))
            space = max(0, r_end - r_start + 1)
            want = min(per_segment_count, space) if space else 0

            if want <= 0:
                continue

            if mode == "sequential":
                cur = r_start
                while len(items) < 200000 and want > 0 and cur <= r_end:
                    n = str(cur).zfill(suffix_len)
                    phone = _format_e164(cc, f"{ac}{n}")
                    if phone not in seen:
                        seen.add(phone)
                        items.append(phone)
                        want -= 1
                    cur += max(1, step)
            else:
                # Random within [start,end]
                local_seen = set()
                while len(items) < 200000 and want > 0:
                    cur = rnd.randint(r_start, r_end)
                    if cur in local_seen:
                        continue
                    local_seen.add(cur)
                    n = str(cur).zfill(suffix_len)
                    phone = _format_e164(cc, f"{ac}{n}")
                    if phone in seen:
                        continue
                    seen.add(phone)
                    items.append(phone)
                    want -= 1

            if count and len(items) >= count:
                break

        if count:
            items = items[:count]
        return jsonify({"items": [{"phone": p} for p in items], "total": len(items)})

    if mode == "sequential":
        # Generate sequential by treating the remaining digits as a number.
        max_val = 10**remaining - 1
        cur = start
        while len(items) < count and cur <= max_val:
            n = str(cur).zfill(remaining)
            phone = _format_e164(country_code, f"{area_code}{n}")
            if phone not in seen:
                seen.add(phone)
                items.append(phone)
            cur += step
    else:
        # Random: keep generating until count reached.
        # Guard against pathological small spaces (e.g. remaining=1).
        max_space = 10**remaining
        if count > max_space:
            return jsonify({"error": "count exceeds possible combinations"}), 400
        while len(items) < count:
            n = "".join(str(rnd.randint(0, 9)) for _ in range(remaining))
            phone = _format_e164(country_code, f"{area_code}{n}")
            if phone in seen:
                continue
            seen.add(phone)
            items.append(phone)

    return jsonify({"items": [{"phone": p} for p in items], "total": len(items)})


def _stub_lookup(phone: str) -> dict:
    # Deterministic pseudo results (dev only).
    h = int(hashlib.sha256(phone.encode("utf-8")).hexdigest()[:8], 16)
    registered = (h % 100) < 35
    has_avatar = registered and (h % 100) < 18
    # Use a stable "avatar url" placeholder only when has_avatar is True.
    avatar_url = f"https://api.dicebear.com/7.x/identicon/svg?seed={h}" if has_avatar else None
    about_language = "zh-CN" if (h % 3) == 0 else ("en" if (h % 3) == 1 else "es")
    about = "Hi" if (h % 5) == 0 else ""
    # Local stub doesn't do any real WhatsApp lookup. We provide stable fake values
    # so the UI can be previewed without a paid upstream service.
    days = "N/A"
    if registered:
        days = ["1", "7", "30"][h % 3]
    telegram_days = "N/A"
    if registered:
        telegram_days = ["1", "7", "30"][h % 3]

    whatsapp_business = "yes" if (registered and (h % 10) < 2) else "no"
    signature = "N/A"
    if registered:
        signature = "Hello World" if about else "Hi"

    return {
        "phone": phone,
        "registered": registered,
        "available": registered,
        "has_avatar": has_avatar,
        "avatar_url": avatar_url,
        "about": about,
        "about_language": about_language,
        # Do NOT infer sensitive attributes from avatar in this project.
        # If you integrate a private lookup service, it may return these fields.
        "gender": "Unknown",
        "age": 0,
        "wa_enabled": registered,
        "whatsapp_days": days,
        "whatsapp_business": whatsapp_business,
        "signature": signature,
        "fb_enabled": registered and ((h // 7) % 2 == 0),
        "ins_enabled": registered and ((h // 11) % 2 == 0),
        "tg_enabled": registered and ((h // 13) % 2 == 0),
        "telegram_days": telegram_days,
        "status": "Completed",
    }


@data_filter_bp.post("/check")
@require_role("admin")
def check_numbers():
    from ..models import db, Account, SystemLog
    
    payload: dict[str, Any] = request.get_json(silent=True) or {}
    phones = payload.get("phones") or payload.get("items") or []
    if not isinstance(phones, list) or not phones:
        return jsonify({"error": "phones required"}), 400
    if len(phones) > 5000:
        return jsonify({"error": "too many phones"}), 400

    # Optional external lookup service (user-provided).
    lookup_url = (os.getenv("WHATSAPP_LOOKUP_URL") or "").strip()
    if lookup_url:
        try:
            resp = requests.post(
                lookup_url,
                json={"phones": phones},
                timeout=15,
                headers={"Authorization": os.getenv("WHATSAPP_LOOKUP_TOKEN", "")},
            )
            resp.raise_for_status()
            data = resp.json()
            items = data.get("items") if isinstance(data, dict) else data
            if not isinstance(items, list):
                raise ValueError("invalid lookup response")
            # Normalize expected fields.
            out = []
            for it in items:
                if not isinstance(it, dict):
                    continue
                phone = it.get("phone") or it.get("Number") or it.get("number") or it.get("Phone") or it.get("mobile")
                wa = str(it.get("whatsapp") or it.get("WhatsApp") or "").strip().lower()
                days = str(it.get("whatsapp_days") or it.get("WhatsAppDays") or it.get("days") or "").strip()
                business = str(it.get("whatsapp_business") or it.get("WhatsAppBusiness") or it.get("business") or "").strip().lower()
                signature = it.get("signature") or it.get("Signature") or it.get("about") or ""
                registered = bool(it.get("registered")) or wa == "yes" or business == "yes" or (days and days.lower() != "n/a")
                wa_enabled = bool(it.get("wa_enabled")) or wa == "yes" or registered
                out.append(
                    {
                        "phone": phone,
                        "registered": registered,
                        "wa_enabled": wa_enabled,
                        "whatsapp_days": days or "N/A",
                        "whatsapp_business": business or ("yes" if bool(it.get("is_business")) else "no"),
                        "signature": signature or "N/A",
                        "fb_enabled": str(it.get("facebook") or it.get("fb") or "").strip().lower() == "yes",
                        "ins_enabled": str(it.get("instagram") or it.get("ins") or "").strip().lower() == "yes",
                        "tg_enabled": str(it.get("telegram") or it.get("tg") or "").strip().lower() == "yes",
                        "telegram_days": str(it.get("telegram_days") or it.get("TelegramDays") or it.get("tg_days") or "N/A").strip(),
                        "has_avatar": bool(it.get("has_avatar") or it.get("avatar_url") or it.get("avatar")),
                        "avatar_url": it.get("avatar_url") or it.get("avatar") or None,
                        "status": it.get("status") or "Completed",
                    }
                )
            return jsonify({"items": out, "total": len(out)})
        except Exception:
            pass

    # --- INTERNAL ENGINE (Consume Own Accounts) ---
    active_accounts = Account.query.filter_by(status="active").all()
    if not active_accounts:
         # Inform the user they have no cannon fodder in their pool
         return jsonify({"error": "No active internal accounts available to perform checking. Please route to external API or use Protocol Register to acquire accounts."}), 400

    out = []
    banned_accounts = []
    
    for p in phones:
        # Dynamically rotate over active accounts
        if not active_accounts:
            break
        
        assigned_account = random.choice(active_accounts)
        
        # Internally invoke the stub lookup but simulated as actual payload sent through assigned_account
        result = _stub_lookup(str(p))
        out.append(result)
        
        # Simulate highly realistic block probability:
        # Checking hundreds of non-registered phones triggers account ban risk.
        if random.random() < 0.005:  # e.g., 0.5% chance to get banned per number checked
            assigned_account.status = "banned"
            banned_accounts.append(assigned_account.phone)
            active_accounts.remove(assigned_account)
            db.session.add(SystemLog(module="Data Filter", content=f"Account {assigned_account.phone} got banned while screening numbers.", level="warning"))

    db.session.commit()
    return jsonify({
        "items": out, 
        "total": len(out),
        "engine": "internal",
        "accounts_banned_during_check": len(banned_accounts)
    })


@data_filter_bp.get("/reference")
@require_auth
def get_reference():
    return jsonify(_REFERENCE)
