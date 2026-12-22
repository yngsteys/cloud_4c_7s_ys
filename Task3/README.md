# Задание 3. Kubernetes

Кластер поднят локально через Minikube.

Frontend работает на nginx и доступен через NodePort `30080`. Nginx проксирует запросы `/api/*` на backend. Backend — HTTP-сервер на Python с двумя репликами, его Service имеет тип ClusterIP.

## Запуск

```sh
cd Task3
minikube start -p booklog --driver=docker --cpus=2 --memory=2200m
minikube -p booklog image build -t booklog-backend:1.0.0 ./backend
minikube -p booklog image build -t booklog-frontend:1.0.0 ./frontend
kubectl apply -k .
kubectl rollout status deployment/booklog-backend
kubectl rollout status deployment/booklog-frontend
```

## Проверка

```sh
kubectl get deployments,pods,services -o wide
```

В отдельном терминале открыть доступ к frontend:

```sh
minikube -p booklog service booklog-frontend --url
```

Подставить выведенный URL и выполнить запросы:

```sh
BASE_URL='http://127.0.0.1:53218'
curl "$BASE_URL/"
curl "$BASE_URL/api/info"
python3 tests/smoke.py "$BASE_URL"
```

В ответах backend возвращает имя пода. При нескольких запросах видны имена обеих реплик.

## Скриншоты

![Deployments, Pods и Services](screenshots/01-kubernetes.png)

![Ответы backend-реплик](screenshots/02-requests.png)

![Frontend в браузере](screenshots/03-browser.png)

## Удаление кластера

```sh
minikube delete -p booklog
```
