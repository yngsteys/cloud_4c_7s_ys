#!/usr/bin/env python3
"""Check the frontend, backend responses and load balancing across replicas."""

import json
import os
import sys
from urllib.request import urlopen

BASE_URL = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("BASE_URL", "")).rstrip("/")
if not BASE_URL:
    raise SystemExit("Укажите URL: python3 tests/smoke.py http://127.0.0.1:PORT")

with urlopen(BASE_URL + "/", timeout=5) as response:
    page = response.read().decode("utf-8")
    assert response.status == 200
    assert "Booklog" in page
print("Frontend: HTML-страница доступна")

pods = set()
for number in range(24):
    with urlopen(BASE_URL + "/api/info", timeout=5) as response:
        payload = json.load(response)
        assert response.status == 200
        assert payload["service"] == "booklog-backend"
        pods.add(payload["pod"])
    print(f"Запрос {number + 1:02d}: {payload['pod']}")

print("Ответившие backend-поды:", ", ".join(sorted(pods)))
if len(pods) < 2:
    raise SystemExit("В ответах виден только один под; повторите проверку и проверьте replicas=2")
print("OK: запросы распределяются между двумя backend-репликами")
