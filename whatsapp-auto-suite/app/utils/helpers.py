def ok(data=None):
    return {"ok": True, "data": data}


def err(message, code=400):
    return {"ok": False, "error": message}, code
