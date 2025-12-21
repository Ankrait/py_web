# Запуск проекта в Docker для локальной разработки

## Предварительные требования

1. **Установите Docker Desktop** для Windows/Mac:
   - [Docker Desktop для Windows](https://www.docker.com/products/docker-desktop)
   - [Docker Desktop для Mac](https://www.docker.com/products/docker-desktop)

2. **Убедитесь, что Docker запущен**:
   - Проверьте иконку Docker в системном трее
   - Выполните в терминале: `docker --version`

## Шаг 1: Настройка проекта

### 1.1 Клонируйте репозиторий (если еще не клонировали)
```bash
git clone <repository-url>
cd py_web
```

### 1.2 Создайте .env файл
```bash
# Копируйте пример
copy .env.example .env
```

### 1.3 Отредактируйте .env файл
Откройте `.env` в любом редакторе и установите:
```env
# Django
SECRET_KEY=docker-secret-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# Database (используйте значения по умолчанию для Docker)
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db  # Важно: это имя сервиса в docker-compose.yml
DB_PORT=5432

# Redis (используйте значение по умолчанию)
REDIS_URL=redis://redis:6379/0

# Telegram Bot (получите у @BotFather)
TELEGRAM_BOT_TOKEN=ваш-токен-бота
API_TOKEN=your-api-token-here

# Остальные настройки оставьте без изменений
```

## Шаг 2: Запуск Docker контейнеров

### 2.1 Постройте образы и запустите контейнеры
```bash
docker-compose up -d
```

Эта команда:
- Соберет Docker образы (первый запуск займет 5-10 минут)
- Создаст и запустит все контейнеры в фоновом режиме (`-d`)

### 2.2 Проверьте статус контейнеров
```bash
docker-compose ps
```

Вы должны увидеть примерно такой вывод:
```
NAME                  COMMAND                  SERVICE   STATUS          PORTS
py_web_db_1         "docker-entrypoint.s…"   db        running (healthy)
py_web_redis_1      "docker-entrypoint.s…"   redis     running (healthy)
py_web_web_1        "sh -c 'python manage…"   web       running (healthy)
```

**Если статус `Up`** - все отлично!

**Если статус `starting`** - подождите еще минуту

**Если статус `exited`** - проверьте логи:
```bash
docker-compose logs web
```

## Шаг 3: Первоначальная настройка Django

### 3.1 Выполните миграции базы данных
```bash
docker-compose exec web python manage.py migrate
```

### 3.2 Создайте суперпользователя
```bash
docker-compose exec web python manage.py createsuperuser
```
Вам будет предложено ввести:
- Имя пользователя
- Email
- Пароль

### 3.3 (Опционально) Загрузите начальные данные
```bash
docker-compose exec web python manage.py loaddata fixtures/initial_data.json
```

## Шаг 4: Проверка работы

### 4.1 Откройте сайт в браузере
- Основной сайт: http://localhost:8000
- Панель администратора: http://localhost:8000/admin
- API документация: http://localhost:8000/api/

### 4.2 Проверьте health endpoint
```bash
curl http://localhost:8000/health/
```

Должен вернуть JSON с статусом `healthy`

### 4.3 Проверьте Telegram бота
```bash
# Запустите бота
docker-compose exec bot python main.py
```

## Полезные команды Docker

### Просмотр логов
```bash
# Логи всех сервисов
docker-compose logs

# Логи конкретного сервиса
docker-compose logs web
docker-compose logs db
docker-compose logs bot

# Логи в реальном времени
docker-compose logs -f web
```

### Перезапуск сервисов
```bash
# Перезапустить все
docker-compose restart

# Перезапустить конкретный сервис
docker-compose restart web
```

### Выполнение команд в контейнере
```bash
# Запуск shell в Django контейнере
docker-compose exec web bash

# Django команды
docker-compose exec web python manage.py shell
docker-compose exec web python manage.py collectstatic
docker-compose exec web python manage.py createsuperuser
```

### Остановка контейнеров
```bash
# Остановить все контейнеры
docker-compose down

# Остановить и удалить тома (удалит все данные!)
docker-compose down -v
```

## Частые проблемы и решения

### Проблема: Порт уже используется
**Ошибка:** `Port 8000 is already allocated`
**Решение:**
```bash
# Найдите процесс, использующий порт
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Mac/Linux

# Или измените порт в docker-compose.yml
ports:
  - "8001:8000"  # Используйте порт 8001
```

### Проблема: База данных не подключается
**Ошибка:** `could not connect to server`
**Решение:**
1. Проверьте статус контейнера db: `docker-compose ps`
2. Проверьте логи: `docker-compose logs db`
3. Убедитесь, что в .env `DB_HOST=db`

### Проблема: Отображается старая версия сайта
**Решение:**
```bash
# Пересоберите образы
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Проблема: Миграции не применяются
**Решение:**
```bash
# Сбросьте миграции
docker-compose exec web python manage.py migrate apps.users zero
docker-compose exec web python manage.py migrate

# Или удалите базу и начните заново
docker-compose down -v
docker-compose up -d
```

### Проблема: Изображения не загружаются
**Решение:**
```bash
# Проверьте права доступа к папке media
# В Windows может понадобиться настроить Shared Drives в Docker Desktop

# Соберите статику
docker-compose exec web python manage.py collectstatic --noinput
```

## Разработка с Docker

### Горячая перезагрузка (Hot Reload)
При изменении Python файлов контейнер web автоматически перезапускается.

### Отладка
Для отладки можно использовать pdb:
```python
import pdb; pdb.set_trace()
```

Или использовать VS Code с Docker расширением.

### Мониторинг
- Посмотреть логи в реальном времени: `docker-compose logs -f`
- Проверить использование ресурсов: `docker stats`

## Производственная сборка

Для продакшена используйте:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

Не забудьте настроить `.env.production` файл с продакшен настройками!