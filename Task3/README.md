# Задание 3. Базовые возможности Kubernetes

В кластере разворачиваются два приложения:

- **backend** — HTTP API на Python, две реплики; возвращает имя пода, обработавшего запрос;
- **frontend** — nginx со статической страницей, проксирует `/api/*` на backend.

`booklog-backend` имеет Service типа `ClusterIP` и доступен только внутри кластера. `booklog-frontend` имеет Service типа `NodePort` с портом `30080`, поэтому доступен снаружи кластера. Для обоих приложений добавлены Dockerfile, readiness/liveness-проверки и ограничения ресурсов.

## Требования

- Docker;
- kubectl;
- Minikube.

## Запуск

```sh
cd Task3
minikube start -p booklog --driver=docker --cpus=2 --memory=2200m
```

Собрать образы непосредственно в окружении Minikube:

```sh
minikube -p booklog image build -t booklog-backend:1.0.0 ./backend
minikube -p booklog image build -t booklog-frontend:1.0.0 ./frontend
```

Проверить наличие образов можно командой `minikube -p booklog image ls | grep booklog`.

Применить все манифесты и дождаться готовности:

```sh
kubectl apply -k .
kubectl rollout status deployment/booklog-backend
kubectl rollout status deployment/booklog-frontend
kubectl get deployments,pods,services -o wide
```

В выводе должно быть два готовых backend-пода (`2/2` у Deployment).

## Внешний доступ и проверка

В отдельном терминале открыть доступ к NodePort-сервису:

```sh
minikube -p booklog service booklog-frontend --url
```

Minikube выведет URL, например `http://127.0.0.1:53218`. Этот терминал должен оставаться открытым. В другом терминале подставить выведенный адрес:

```sh
BASE_URL='http://127.0.0.1:53218'
curl "$BASE_URL/"
curl "$BASE_URL/api/info"
python3 tests/smoke.py "$BASE_URL"
```

Автотест проверяет HTML-страницу, выполняет 24 запроса и показывает имена ответивших подов. Имена backend-подов должны различаться — это демонстрирует распределение запросов между репликами.

Также можно открыть `$BASE_URL` в браузере и несколько раз нажать кнопку «Отправить запрос».

Локальные тесты backend без кластера:

```sh
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Результаты фактической проверки

Манифесты были применены в Minikube. Backend запущен в двух репликах, внешние запросы через frontend распределились между обоими подами.

![Deployments, Pods и Services](screenshots/01-kubernetes.png)

![Ответы двух backend-реплик](screenshots/02-requests.png)

![Frontend и ответ backend в браузере](screenshots/03-browser.png)

Фактические выводы команд сохранены в каталоге `evidence/`.

## Удаление

```sh
minikube delete -p booklog
```
