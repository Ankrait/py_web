#!/bin/bash

echo "========================================"
echo "Запуск проекта 'Что почитать' в Docker"
echo "========================================"
echo

# Проверяем наличие Docker
if ! command -v docker &> /dev/null; then
    echo "[ОШИБКА] Docker не найден!"
    echo "Пожалуйста, установите Docker с https://www.docker.com/products/docker-desktop"
    exit 1
fi

echo "[OK] Docker найден"
echo

# Проверяем наличие Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "[ОШИБКА] Docker Compose не найден!"
    exit 1
fi

echo "[OK] Docker Compose найден"
echo

# Проверяем наличие .env файла
if [ ! -f .env ]; then
    echo "Создание .env файла из .env.example..."
    cp .env.example .env
    echo
    echo "[ВНИМАНИЕ] Отредактируйте .env файл и установите TELEGRAM_BOT_TOKEN"
    echo "После редактирования нажмите Enter для продолжения..."
    read -r
fi

# Запускаем Docker
echo "Запуск Docker контейнеров..."
echo "Это может занять несколько минут при первом запуске..."
echo

docker-compose up -d

# Проверяем статус
echo
echo "Проверка статуса контейнеров:"
docker-compose ps

echo
echo "========================================"
echo "========================================"
echo

# Ждем запуска сервисов
sleep 10

# Проверяем, запущен ли веб-сервер
if docker-compose exec -T web python manage.py check --deploy > /dev/null 2>&1; then
    echo "[OK] Django запущен!"
    echo
    echo "Сайт доступен по адресу: http://localhost:8000"
    echo "Панель администратора: http://localhost:8000/admin"
    echo

    # Предлагаем создать суперпользователя
    read -p "Создать суперпользователя? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Создание суперпользователя..."
        docker-compose exec -T web python manage.py createsuperuser
    fi

    echo
    echo "Для просмотра логов выполните: docker-compose logs -f"
    echo "Для остановки выполните: docker-compose down"
    echo
    echo "========================================"
else
    echo "[ОШИБКА] Не удалось запустить Django"
    echo
    echo "Проверьте логи:"
    echo "docker-compose logs web"
    echo
    echo "Для перезапуска выполните:"
    echo "docker-compose restart"
fi