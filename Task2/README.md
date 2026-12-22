# Задание 2. Docker

Приложение для каталога книг. Контейнер `api` запускает Flask/Gunicorn, контейнер `database` — PostgreSQL 16.

API обращается к базе по имени сервиса `database`. Данные PostgreSQL хранятся в томе `booklog_postgres`.

## Запуск

```sh
cd Task2
docker compose up --build -d --wait
```

## Проверка

Добавить книгу и получить список через API.

```sh
curl --json '{"title":"Пикник на обочине","author":"Аркадий и Борис Стругацкие"}' \
  localhost:8080/api/books
curl localhost:8080/api/books
```

Проверить записи в PostgreSQL.

```sh
docker compose exec database psql -U booklog -d booklog -c 'TABLE books;'
```

Перезапустить контейнеры и снова получить список. Добавленные записи должны сохраниться.

```sh
docker compose restart
docker compose up -d --wait
curl localhost:8080/api/books
```

Та же проверка в автоматическом режиме:

```sh
python3 tests/smoke.py
```

## Скриншоты

![API и PostgreSQL](screenshots/01-api-and-database.png)

![Данные после перезапуска](screenshots/02-persistence.png)

## Остановка

```sh
docker compose down
```
