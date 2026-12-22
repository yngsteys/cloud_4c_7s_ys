# Задание 1. Виртуальная машина в облаке

Используется Yandex Cloud. ВМ `booklog-cloud` создана с Ubuntu 24.04 и динамическим публичным IP.

HTTP-сервис написан на Python. Скрипт `setup.sh` устанавливает его в `/opt/booklog` и настраивает запуск через systemd на порту 80.

## Запуск

Путь к SSH-ключу подставить свой.

```sh
cd Task1
scp -i ~/.ssh/id_ed25519 app.py setup.sh steys@153.51.190.148:/tmp/
ssh -i ~/.ssh/id_ed25519 steys@153.51.190.148 \
  'chmod +x /tmp/setup.sh && sudo /tmp/setup.sh'
```

## Проверка

```sh
curl http://153.51.190.148/
curl http://153.51.190.148/health
```

Страница также доступна в браузере: `http://153.51.190.148/`.

IP динамический, поэтому после остановки и повторного запуска ВМ адрес изменится.

## Скриншоты

| ВМ | Приложение |
| --- | --- |
| ![ВМ](screenshots/01-vm-overview.png) | ![Приложение](screenshots/02-cloud-application.png) |
