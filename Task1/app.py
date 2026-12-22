#!/usr/bin/env python3
"""Small standard-library web service for the cloud VM assignment."""

import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Booklog — облачный сервис</title>
  <style>
    body { max-width: 720px; margin: 12vh auto; padding: 0 24px;
           font: 18px/1.6 system-ui, sans-serif; color: #182230; }
    main { border: 1px solid #d9e2ec; border-radius: 18px; padding: 36px; }
    h1 { margin-top: 0; color: #3157a4; }
    code { background: #eef2f7; padding: 2px 6px; border-radius: 5px; }
  </style>
</head>
<body><main>
  <h1>Booklog</h1>
  <p>Простой сервис для будущего каталога прочитанных книг.</p>
  <p>Приложение запущено на виртуальной машине и отвечает на HTTP-запросы.</p>
  <p>Состояние сервиса: <a href="/health"><code>/health</code></a></p>
</main></body></html>
"""


class BooklogHandler(BaseHTTPRequestHandler):
    server_version = "Booklog/1.0"

    def send_payload(self, status, body, content_type):
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):  # noqa: N802 - required by BaseHTTPRequestHandler
        if self.path == "/":
            self.send_payload(200, PAGE, "text/html; charset=utf-8")
        elif self.path == "/health":
            body = json.dumps({
                "status": "ok",
                "service": "booklog-cloud",
                "time": datetime.now(timezone.utc).isoformat(),
            })
            self.send_payload(200, body, "application/json; charset=utf-8")
        else:
            self.send_payload(404, "Страница не найдена\n", "text/plain; charset=utf-8")

    def log_message(self, message_format, *args):
        print(f"{self.address_string()} - {message_format % args}", flush=True)


def main():
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("0.0.0.0", port), BooklogHandler)
    print(f"Booklog listens on 0.0.0.0:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
