import unittest
from http.client import HTTPConnection
from threading import Thread

from app import BooklogHandler
from http.server import ThreadingHTTPServer


class BooklogCloudTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), BooklogHandler)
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
        content_type = response.getheader("Content-Type")
        connection.close()
        return response.status, body, content_type

    def test_main_page(self):
        status, body, content_type = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn("Booklog", body)
        self.assertIn("text/html", content_type)

    def test_health(self):
        status, body, content_type = self.request("/health")
        self.assertEqual(status, 200)
        self.assertIn('"status": "ok"', body)
        self.assertIn("application/json", content_type)

    def test_unknown_path(self):
        status, _, _ = self.request("/missing")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
