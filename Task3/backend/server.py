import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from socket import gethostname


class BackendHandler(BaseHTTPRequestHandler):
    server_version = "BooklogBackend/1.0"

    def reply(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802 - required by BaseHTTPRequestHandler
        if self.path == "/health":
            self.reply(200, {"status": "ok"})
        elif self.path == "/api/info":
            self.reply(200, {
                "service": "booklog-backend",
                "message": "Запрос успешно прошёл через frontend",
                "pod": gethostname(),
                "time": datetime.now(timezone.utc).isoformat(),
            })
        else:
            self.reply(404, {"error": "unknown route"})

    def log_message(self, message_format, *args):
        print(f"backend {gethostname()}: {message_format % args}", flush=True)


def create_server(port=8080):
    return ThreadingHTTPServer(("0.0.0.0", port), BackendHandler)


def main():
    port = int(os.environ.get("PORT", "8080"))
    server = create_server(port)
    print(f"Backend listens on port {port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
