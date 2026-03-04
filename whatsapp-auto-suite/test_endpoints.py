import sys
import os
import requests
import jwt

token = jwt.encode({"username": "admin", "role": "admin"}, "dev", algorithm="HS256")
headers = {"Authorization": f"Bearer {token}"}

endpoints = [
    "http://127.0.0.1:5001/api/accounts/",
    "http://127.0.0.1:5001/api/tags/list",
    "http://127.0.0.1:5001/api/accounts/?is_hold=true"
]

for url in endpoints:
    print(f"\n--- GET {url} ---")
    try:
        r = requests.get(url, headers=headers)
        print(f"Status: {r.status_code}")
        if r.status_code == 500:
            print("Response:", r.text[:500])
        else:
            print("Response:", r.text[:200])
    except Exception as e:
        print("Error:", e)
