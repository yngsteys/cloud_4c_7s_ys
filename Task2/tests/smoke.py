#!/usr/bin/env python3
"""Integration check: create a book, restart containers, verify persistence."""

import json
import subprocess
import time
import uuid
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8080"
TASK_DIR = Path(__file__).resolve().parents[1]


def request(method, path, payload=None):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"} if body else {}
    req = Request(BASE_URL + path, data=body, headers=headers, method=method)
    with urlopen(req, timeout=5) as response:
        return response.status, json.load(response)


def wait_until_ready():
    for attempt in range(40):
        try:
            status, body = request("GET", "/health")
            if status == 200 and body["status"] == "ok":
                return
        except (URLError, HTTPError, ConnectionError, TimeoutError):
            pass
        time.sleep(1)
    raise RuntimeError("API не стал доступен после перезапуска")


def main():
    wait_until_ready()
    title = f"Проверка {uuid.uuid4().hex[:8]}"
    status, created = request("POST", "/api/books", {
        "title": title,
        "author": "Автоматический тест",
    })
    assert status == 201, status
    book_id = created["id"]
    print(f"Создана книга: id={book_id}, title={title!r}")

    subprocess.run(["docker", "compose", "restart"], cwd=TASK_DIR, check=True)
    wait_until_ready()

    _, books = request("GET", "/api/books")
    restored = next((book for book in books if book["id"] == book_id), None)
    assert restored is not None, "Запись исчезла после перезапуска"
    assert restored["title"] == title
    assert restored["author"] == "Автоматический тест"
    print("OK: запись сохранилась после перезапуска обоих контейнеров")


if __name__ == "__main__":
    main()
