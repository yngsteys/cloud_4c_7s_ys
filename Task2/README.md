# Задание 2. Основы контейнеризации

Booklog — небольшой каталог книг. Система состоит из двух контейнеров:

- `api` — Flask/Gunicorn, принимает HTTP-запросы на порту `8000`;
- `database` — PostgreSQL 16, хранит названия и авторов книг.

Контейнеры связаны внутренней сетью Docker Compose. API обращается к БД по имени сервиса `database`. Каталог PostgreSQL подключён как именованный volume `booklog_postgres`, поэтому записи сохраняются при перезапуске и пересоздании контейнеров.

## Запуск

Нужны Docker Engine и Docker Compose v2.

```sh
cd Task2
docker compose up --build -d --wait
docker compose ps
```

## Ручная проверка

Добавить книгу:

```sh
curl -i -X POST http://127.0.0.1:8080/api/books \
  -H 'Content-Type: application/json' \
  -d '{"title":"Пикник на обочине","author":"Аркадий и Борис Стругацкие"}'
```

Получить каталог и проверить состояние:

```sh
curl http://127.0.0.1:8080/api/books
curl http://127.0.0.1:8080/health
```

Проверить данные непосредственно в PostgreSQL:

```sh
docker compose exec database \
  psql -U booklog -d booklog -c 'TABLE books;'
```

## Проверка сохранности данных

Перезапустить оба контейнера и снова получить список:

```sh
docker compose restart
docker compose up -d --wait
curl http://127.0.0.1:8080/api/books
```

Добавленная книга должна остаться с прежним `id`.

Тот же сценарий автоматизирован: тест создаёт уникальную запись, перезапускает контейнеры и ищет её после восстановления API.

```sh
python3 tests/smoke.py
```

Юнит-тесты проверки API и валидации:

```sh
python3 -m pip install -r api/requirements.txt
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Результаты фактической проверки

API и PostgreSQL были собраны и запущены в Docker. Обе проверки пройдены: данные доступны через API и сохраняются после перезапуска и пересоздания контейнеров.

![Контейнеры и данные PostgreSQL](screenshots/01-api-and-database.png)

![Сохранность данных после перезапуска](screenshots/02-persistence.png)

Фактические выводы команд сохранены в каталоге `evidence/`.

## Остановка

Остановить контейнеры, сохранив данные:

```sh
docker compose down
docker compose up -d --wait
```

Удалить контейнеры **и все данные** (использовать только для чистого сброса):

```sh
docker compose down -v
```

## Docker Hub (дополнительно)

После замены `YOUR_DOCKERHUB_LOGIN` на свой логин образы можно опубликовать так:

```sh
docker build -t YOUR_DOCKERHUB_LOGIN/booklog-api:1.0.0 ./api
docker build -t YOUR_DOCKERHUB_LOGIN/booklog-db:1.0.0 ./db
docker push YOUR_DOCKERHUB_LOGIN/booklog-api:1.0.0
docker push YOUR_DOCKERHUB_LOGIN/booklog-db:1.0.0
```
