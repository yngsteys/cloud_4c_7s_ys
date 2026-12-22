import json
import sys
import unittest
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from server import create_server  # noqa: E402


class BackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, path):
        connection = HTTPConnection("127.0.0.1", self.port, timeout=3)
        connection.request("GET", path)
        response = connection.getresponse()
        body = response.read().decode("utf-8")
        connection.close()
        return response.status, body

    def test_info_contains_pod_name(self):
        status, body = self.request("/api/info")
        payload = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual(payload["service"], "booklog-backend")
        self.assertTrue(payload["pod"])
        self.assertIn("frontend", payload["message"])

    def test_health(self):
        status, body = self.request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})

    def test_not_found(self):
        status, _ = self.request("/wrong")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
