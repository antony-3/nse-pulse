import json
from workers import fetch

def sb_headers(key):
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
        "User-Agent": "NSE-Stock-Ranker-Backend/1.0",
    }

async def cf_fetch(url, method="GET", headers=None, body=None):
    opts = {"method": method, "headers": headers or {}}
    if body is not None:
        opts["body"] = json.dumps(body)
    res = await fetch(url, **opts)
    text = await res.text()
    try:
        return res.status, json.loads(text)
    except Exception:
        return res.status, text
