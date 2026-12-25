"""Check that every official source url in the knowledge base still answers. Run before a demo.

    python scripts/check_sources.py
"""
import json
import os
import sys

import httpx

PATH = os.path.join(os.path.dirname(__file__), "..", "app", "knowledge", "sources.json")
bad = 0
for p in json.load(open(PATH, encoding="utf-8"))["passages"]:
    try:
        r = httpx.get(p["url"], follow_redirects=True, timeout=20, headers={"User-Agent": "vaani-setu-source-check"})
        ok = r.status_code < 400
    except httpx.HTTPError as e:
        ok, r = False, e
    bad += not ok
    print(("OK  " if ok else "FAIL"), p["id"], p["url"], "" if ok else r)
    if p["verification"]["state"] != "confirmed":
        print("     to confirm:", p["verification"]["note"])
sys.exit(1 if bad else 0)
