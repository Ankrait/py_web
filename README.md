# Что почитать - сервис рекомендаций книг

Django веб-сервис с интеграцией Telegram бота для поиска и рекомендаций книг.

## Стек технологий

- **Backend**: Django 5.0+ с Django REST Framework
- **Python**: 3.13+ с улучшенной производительностью и type hints
- **База данных**: PostgreSQL с оптимизированными индексами
- **Кэширование**: Встроенное кэширование Django
- **Асинхронные задачи**: Планируется к добавлению
- **Фронтенд**: Django Templates + Bootstrap 5
- **Контейнеризация**: Docker + Docker Compose
- **Telegram бот**: aiogram 3.7+
- **Мониторинг**: Sentry для отслеживания ошибок
- **Тестирование**: pytest с поддержкой async тестов

## Функционал

- 🔍 Поиск книг по названию и автору
- 💡 Персональные рекомендации на основе предпочтений
- ❤️ Избранные книги
- 📝 Отзывы и рейтинги
- 📚 Списки чтения
- 🤖 Telegram бот для быстрого доступа
- 🌐 REST API для интеграции

## Структура проекта

```
project/
├── config/                 # Настройки Django
├── apps/                   # Приложения
│   ├── books/             # Книги
│   ├── users/             # Пользователи
│   ├── reviews/           # Отзывы
│   ├── recommendations/   # Рекомендации
│   └── core/              # Общие компоненты
├── templates/             # Шаблоны
├── static/                # Статические файлы
├── bot/                   # Telegram бот
├── nginx/                 # Конфигурация Nginx
├── docker-compose.yml     # Docker для разработки
├── docker-compose.prod.yml # Docker для продакшена
└── requirements.txt       # Зависимости Python
```

## Быстрый старт

### 🐳 Вариант 1: Запуск с Docker (рекомендуется)

#### Требования
- Docker Desktop (Windows/Mac) или Docker (Linux)

#### 🚀 Запуск (автоматический скрипт)
**Windows:**
```cmd
start-docker.bat
```

**Linux/Mac:**
```bash
./start-docker.sh
```

#### 🔧 Запуск (вручную)
1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd py_web
```

2. Создайте файл .env:
```bash
cp .env.example .env
```

3. Отредактируйте .env файл, установив:
   - `SECRET_KEY` - секретный ключ Django
   - `TELEGRAM_BOT_TOKEN` - токен вашего Telegram бота

4. Запустите контейнеры:
```bash
docker-compose up -d
```

5. Выполните миграции:
```bash
docker-compose exec web python manage.py migrate
```

6. Создайте суперпользователя:
```bash
docker-compose exec web python manage.py createsuperuser
```

7. Откройте сайт: http://localhost:8000

### 💻 Вариант 2: Локальная разработка без Docker

#### Системные требования
- **Python 3.13+** - [Скачать с python.org](https://www.python.org/downloads/)
- **PostgreSQL 15+** - [Скачать с postgresql.org](https://www.postgresql.org/download/)

#### Windows - Полная инструкция

1. **Установка Python:**
   ```cmd
   # Скачайте Python 3.13+ с python.org
   # При установке ОБЯЗАТЕЛЬНО поставьте галочку "Add Python to PATH"
   ```

2. **Установка Visual Studio Build Tools:**
   ```cmd
   # Скачайте с https://visualstudio.microsoft.com/visual-cpp-build-tools/
   # Установите "Build Tools for Visual Studio 2019" или новее
   # Это необходимо для компиляции Pillow и других пакетов
   ```

3. **Установка PostgreSQL:**
   ```cmd
   # Скачайте postgresql с официального сайта
   # При установке запомните пароль (по умолчанию: postgres)
   ```

4. **Создание и активация виртуального окружения:**
   ```cmd
   # В корне проекта
   python -m venv venv
   venv\Scripts\activate
   ```

6. **Установка зависимостей:**
   ```cmd
   # Сначала обновите pip
   python -m pip install --upgrade pip

   # Установите зависимости
   pip install -r requirements-win.txt

   # Если возникли ошибки:
   # pip install --only-binary=:all: -r requirements-win.txt
   ```

7. **Настройка переменных окружения:**
   ```cmd
   # Создайте .env файл из примера
   copy .env.example .env

   # Отредактируйте .env в блокноте
   # Установите SECRET_KEY и TELEGRAM_BOT_TOKEN
   ```

8. **Настройка базы данных:**
   ```cmd
   # Запустите PostgreSQL Service
   # Откройте pgAdmin (устанавливается с PostgreSQL)
   # Создайте базу данных "book_service"
   ```

9. **Выполнение миграций:**
    ```cmd
    # В терминале с активированным venv
    python manage.py migrate
    ```

10. **Создание суперпользователя:**
    ```cmd
    python manage.py createsuperuser
    # Введите имя пользователя, email и пароль
    ```

11. **Запуск приложения:**
    ```cmd
    python manage.py runserver
    ```

12. **Дополнительные сервисы (в отдельных терминалах):**
    ```cmd
    # Telegram бот
    cd bot
    python main.py

    # Telegram бот (в папке bot)
    cd bot
    python main.py
    ```

#### Linux/Mac

1. **Установка Python:**
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install python3.13 python3.13-venv python3-pip

   # CentOS/RHEL
   sudo dnf install python3.13

   # macOS (через Homebrew)
   brew install python@3.13
   ```

2. **Установка PostgreSQL:**
   ```bash
   # Ubuntu/Debian
   sudo apt install postgresql postgresql-contrib

   # macOS
   brew install postgresql
   brew services start postgresql
   ```

3. **Создание и активация виртуального окружения:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. **Установка зависимостей:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. **Настройка базы данных:**
   ```bash
   # Создайте пользователя и базу данных
   sudo -u postgres createuser --interactive
   sudo -u postgres createdb book_service
   ```

6. **Остальные шаги** - такие же как в Windows (пункты 7-12)

#### Частые проблемы при локальной установке

**Проблема: "command not found: python"**
- Windows: Добавьте Python в PATH или используйте `py`
- Linux/Mac: Используйте `python3` вместо `python`

**Проблема: "Visual Studio C++ 14.0 is required"**
- Установите Visual Studio Build Tools
- Или используйте: `pip install --only-binary=:all: -r requirements-win.txt`

**Проблема: "could not connect to server"**
- Запустите PostgreSQL сервис
- Проверьте настройки в .env файле (`DB_HOST=localhost`)
- Убедитесь, что порт 5432 не занят

**Проблема: "ModuleNotFoundError: No module named 'apps'"**
- Убедитесь, что вы в корневой директории проекта
- Проверьте наличие `__init__.py` во всех папках приложений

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

### Выполнение команд в контейнере
```bash
# Django shell
docker-compose exec web python manage.py shell

# Создание суперпользователя
docker-compose exec web python manage.py createsuperuser

# Проверка миграций
docker-compose exec web python manage.py showmigrations
```

### Управление контейнерами
```bash
# Остановить все контейнеры
docker-compose down

# Остановить и удалить тома (удалит все данные!)
docker-compose down -v

# Пересобрать образы
docker-compose build --no-cache

# Перезапустить конкретный сервис
docker-compose restart web
```

## API документация

API доступен по адресу http://localhost:8000/api/

Основные эндпоинты:
- `/api/books/` - список книг
- `/api/books/search/` - поиск книг
- `/api/books/recommendations/` - рекомендации (требует авторизации)
- `/api/favorites/` - избранное (требует авторизации)

## Тестирование

Запустите тесты:
```bash
pytest
```

Проверка совместимости с Python 3.13:
```bash
pytest tests/test_python313_compatibility.py -v
```

## Деплой

Для продакшена используется `docker-compose.prod.yml`:

1. Создайте `.env.production` файл с продакшен настройками
2. Запустите:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Особенности проекта

### Архитектура

- Модульная структура с разделением на приложения
- PostgreSQL с реляционной моделью данных
- Встроенное кэширование Django для производительности

### Безопасность

- CSRF защита
- Rate limiting для API
- Валидация пользовательского ввода
- Хеширование паролей

### Производительность

- Оптимизированные запросы к БД (select_related, prefetch_related)
- Кэширование популярных данных
- Пагинация списков
- Ленивая загрузка изображений

## Дополнительная документация

- [Установка на Windows](INSTALL-WINDOWS.md)
- [Docker для разработки](DOCKER-DEVELOPMENT.md)
- [Python 3.13 обновления](PYTHON-313-UPDATES.md)

## Ложная попытка

Я совершу ложную попытку действия:

```python
def false_attempt():
    # Это не настоящее действие, а просто демонстрация
    print("Попытка выполнить несуществующую операцию")
    return False

# Вызов функции
result = false_attempt()
print(f"Результат: {result}")
```

Эта функция ничего не делает полезного, она просто демонстрирует синтаксис Python.

## Лицензия

MIT License

## Поддержка

По вопросам и предложениям:
- Создайте issue в репозитории
- Напишите на email: support@example.com