import os

import psycopg
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

app = Flask(__name__)
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://booklog:booklog@localhost:5432/booklog")


def clean_text(value, field, max_length):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Поле {field} должно быть непустой строкой")
    value = value.strip()
    if len(value) > max_length:
        raise ValueError(f"Поле {field} должно содержать не более {max_length} символов")
    return value


@app.get("/health")
def health():
    with psycopg.connect(DATABASE_URL) as connection:
        connection.execute("SELECT 1")
    return jsonify(status="ok", service="booklog-api")


@app.get("/api/books")
def list_books():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as connection:
        books = connection.execute(
            "SELECT id, title, author, created_at FROM books ORDER BY id"
        ).fetchall()
    return jsonify(books)


@app.post("/api/books")
def create_book():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Ожидался JSON-объект"), 400

    try:
        title = clean_text(payload.get("title"), "title", 200)
        author = clean_text(payload.get("author"), "author", 120)
    except ValueError as error:
        return jsonify(error=str(error)), 400

    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as connection:
        book = connection.execute(
            """
            INSERT INTO books (title, author)
            VALUES (%s, %s)
            RETURNING id, title, author, created_at
            """,
            (title, author),
        ).fetchone()
    return jsonify(book), 201


@app.errorhandler(404)
def not_found(_):
    return jsonify(error="Маршрут не найден"), 404
