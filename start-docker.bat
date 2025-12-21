@echo off
echo ========================================
echo Запуск проекта "Что почитать" в Docker
echo ========================================
echo.

:: Проверяем наличие Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Docker не найден!
    echo Пожалуйста, установите Docker Desktop с https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo [OK] Docker найден
echo.

:: Проверяем наличие .env файла
if not exist .env (
    echo Создание .env файла из .env.example...
    copy .env.example .env >nul
    echo.
    echo [ВНИМАНИЕ] Отредактируйте .env файл и установите TELEGRAM_BOT_TOKEN
    echo После редактирования нажмите любую клавишу для продолжения...
    pause >nul
)

:: Запускаем Docker
echo Запуск Docker контейнеров...
echo Это может занять несколько минут при первом запуске...
echo.

docker-compose up -d

:: Проверяем статус
echo.
echo Проверка статуса контейнеров:
docker-compose ps

echo.
echo ========================================
echo ========================================
echo.

:: Проверяем, запущен ли веб-сервер
timeout /t 5 /nobreak >nul
docker-compose exec web python manage.py migrate >nul 2>&1

if errorlevel 0 (
    echo [OK] Django запущен!
    echo.
    echo Сайт доступен по адресу: http://localhost:8000
    echo Панель администратора: http://localhost:8000/admin
    echo.

    :: Предлагаем создать суперпользователя
    set /p create_superuser="Создать суперпользователя? (y/n): "
    if /i "%create_superuser%"=="y" (
        echo Создание суперпользователя...
        docker-compose exec -T web python manage.py createsuperuser
    )

    echo.
    echo Для просмотра логов выполните: docker-compose logs -f
    echo Для остановки выполните: docker-compose down
    echo.
    echo ========================================
) else (
    echo [ОШИБКА] Не удалось запустить Django
    echo.
    echo Проверьте логи:
    echo docker-compose logs web
    echo.
    echo Для перезапуска выполните:
    echo docker-compose restart
)

pause