import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "api"))

from app import app, clean_text  # noqa: E402


class ValidationTests(unittest.TestCase):
    def test_clean_text_strips_whitespace(self):
        self.assertEqual(clean_text("  Название  ", "title", 200), "Название")

    def test_clean_text_rejects_empty_value(self):
        with self.assertRaises(ValueError):
            clean_text("   ", "title", 200)

    def test_clean_text_rejects_long_value(self):
        with self.assertRaises(ValueError):
            clean_text("x" * 201, "title", 200)


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_post_rejects_non_json(self):
        response = self.client.post("/api/books", data="plain text")
        self.assertEqual(response.status_code, 400)

    def test_post_rejects_missing_author(self):
        response = self.client.post("/api/books", json={"title": "Book"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("author", response.get_json()["error"])

    @patch("app.psycopg.connect")
    def test_post_creates_book(self, connect):
        connection = MagicMock()
        connect.return_value.__enter__.return_value = connection
        connection.execute.return_value.fetchone.return_value = {
            "id": 7,
            "title": "Пикник на обочине",
            "author": "Аркадий и Борис Стругацкие",
            "created_at": "2026-01-01T00:00:00+00:00",
        }

        response = self.client.post("/api/books", json={
            "title": " Пикник на обочине ",
            "author": " Аркадий и Борис Стругацкие ",
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["id"], 7)
        sql, params = connection.execute.call_args.args
        self.assertIn("INSERT INTO books", sql)
        self.assertEqual(params, ("Пикник на обочине", "Аркадий и Борис Стругацкие"))

    @patch("app.psycopg.connect")
    def test_get_returns_books(self, connect):
        connection = MagicMock()
        connect.return_value.__enter__.return_value = connection
        connection.execute.return_value.fetchall.return_value = [
            {"id": 1, "title": "Book", "author": "Author", "created_at": "2026-01-01"}
        ]
        response = self.client.get("/api/books")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()[0]["title"], "Book")


if __name__ == "__main__":
    unittest.main()
