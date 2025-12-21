# Задача python web-сервис на Django

## Тема Веб-сервис + ТГ «Что почитать» / «Аннотации книг». [Рекомендации по учебной литературы]

## Функционал ПО должен включать:

1. UI/UX
2. модуль «Регистрация и авторизации пользователя»
3. работу с БД (PostgreSQL)
4. Unit-тесты
5. Развертывание в docker
6. Интеграция с TG-ботом из проекта

## Необходимо использовать

1. Web-scraping (beautifulsoul, selenium, scrapy)
2. Реализовать Бэкенд + тг бот + Фронт
3. Логирование нужно только на бэкенде. Не должно логировать слишком много, только основные функции и важные ошибки
4. Все текста: логирование, текст для пользователя, ошибки и прочее должны быть на русском языке
5. Комментарии в коде должны быть только в для функций в формате DocString, при этом должны ёмко описывать функцию без лишней информации. комментарии в коде можно использовать только в крайне важных случаях
6. В коде не нужно реализовывать ничего лишнего, максимум 2 middleware для каждого приложения (бэк/фронт/бот)

## Продуманная бизнес-логика и архитектура

### Основные фичи:

1. **Поиск и рекомендации книг:**

   - Поиск по названию, автору, жанру, ключевым словам
   - Персональные рекомендации на основе предпочтений пользователя
   - Топы книг по категориям
   - Новинки литературы

2. **Профиль пользователя:**

   - Избранные книги
   - История прочитанного
   - Рейтинги и отзывы
   - Настройки предпочтений (жанры, авторы)

3. **Социальные функции:**

   - Обзоры и рецензии пользователей
   - Комментарии к книгам
   - Списки "Хочу прочитать"

4. **TG-бот функции:**
   - Быстрый поиск книг
   - Получение ежедневных рекомендаций
   - Уведомления о новинках
   - Сохранение в избранное через бота

### Основные страницы на фронте:

1. Главная страница с подборками и новостями
2. Каталог/Поиск книг
3. Страница книги с детальной информацией
4. Личный кабинет пользователя
5. Страница авторизации/регистрации
6. Страница с отзывами и рецензиями

### Архитектура БД:

**PostgreSQL (основное хранилище):**

```sql
-- Таблица пользователей
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(150) UNIQUE NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    is_active BOOLEAN DEFAULT TRUE,
    is_staff BOOLEAN DEFAULT FALSE,
    date_joined TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Таблица авторов
CREATE TABLE authors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    biography TEXT,
    birth_date DATE,
    photo_url VARCHAR(500)
);

-- Таблица жанров
CREATE TABLE genres (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT
);

-- Таблица книг (связующая для many-to-many)
CREATE TABLE books (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    isbn VARCHAR(20) UNIQUE,
    publication_date DATE,
    cover_url VARCHAR(500),
    publisher VARCHAR(200),
    pages_count INTEGER,
    language VARCHAR(50) DEFAULT 'ru',
    average_rating DECIMAL(3,2) DEFAULT 0.00,
    rating_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Промежуточная таблица книг и авторов (many-to-many)
CREATE TABLE book_authors (
    id SERIAL PRIMARY KEY,
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    author_id INTEGER REFERENCES authors(id) ON DELETE CASCADE,
    UNIQUE(book_id, author_id)
);

-- Промежуточная таблица книг и жанров (many-to-many)
CREATE TABLE book_genres (
    id SERIAL PRIMARY KEY,
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    genre_id INTEGER REFERENCES genres(id) ON DELETE CASCADE,
    UNIQUE(book_id, genre_id)
);

-- Таблица отзывов
CREATE TABLE reviews (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, book_id)
);

-- Таблица избранного
CREATE TABLE favorites (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, book_id)
);

-- Таблица списков чтения
CREATE TABLE reading_lists (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    is_public BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Промежуточная таблица для книг в списках чтения
CREATE TABLE reading_list_books (
    id SERIAL PRIMARY KEY,
    list_id INTEGER REFERENCES reading_lists(id) ON DELETE CASCADE,
    book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(list_id, book_id)
);

-- Таблица для кэша рекомендаций (использует встроенное кэширование Django)
CREATE TABLE recommendation_cache (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    book_ids INTEGER[], -- массив ID книг
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);
```

**Django модели:**
- Использование Django ORM с PostgreSQL через `psycopg2`
- Встроенные механизмы кэширования Django (локальное и memcached)
- Full-text search через Django или PostgreSQL встроенный поиск

### Дополнительный функционал:

1. **Логирование:**

   - Уровни: INFO (основные операции), WARNING (неожиданные ситуации), ERROR (ошибки)
   - Логирование: авторизация, поиск книг, ошибки API, операции TG-бота
   - Формат: время, уровень, модуль, сообщение

2. **Обработка ошибок:**

   - Кастомные обработчики для 404, 403, 500
   - Валидация входных данных
   - Обработка ошибок внешних API

2. **API эндпоинты для TG-бота:**
   - `/api/books/search/` - поиск книг
   - `/api/books/{id}/` - детальная информация о книге
   - `/api/books/recommendations/` - персональные рекомендации
   - `/api/users/favorites/` - управление избранным
   - `/api/reviews/` - получение и создание отзывов

3. **Обработка ошибок:**
   - Кастомные обработчики для 404, 403, 500
   - Валидация входных данных
   - Обработка ошибок внешних API

4. **Безопасность:**
   - CSRF защита
   - Rate limiting для API эндпоинтов
   - Валидация пользовательского ввода
   - Хеширование паролей
   - Токен аутентификация для TG-бота

### Стек технологий:

**Django (единое приложение):**

- Django 4.2+ с Django REST Framework (для API эндпоинтов TG-бота)
- psycopg2-binary (для PostgreSQL)
- psycopg2 (production версия для PostgreSQL)
- celery (для фоновых задач)
- scrapy (для парсинга)
- python-decouple (для настроек)
- gunicorn (WSGI сервер)
- django-filter (для фильтрации)
- django-extensions (для утилит разработки)
- bootstrap5 (для стилизации)
- crispy-forms (для красивых форм)
- django-debug-toolbar (для разработки)


**TG-бот:**

- aiogram 3.x
- python-telegram-bot

**Тестирование:**

- pytest + pytest-django
- pytest-cov (coverage)
- factory-boy (для создания тестовых данных)

**Docker:**

- docker-compose для оркестрации
- multi-stage builds для оптимизации образов
- postgres:latest образ для БД

### Web-scraping источники:

1. LiveLib (для отзывов и рейтингов)
2. Лабиринт (для аннотаций и метаданных)
3. Amazon Books (для англоязычной литературы)

### Структура проекта:

```
project/
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   └── production.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── books/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py (для API)
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── admin.py
│   │   └── migrations/
│   ├── users/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py (для API)
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── admin.py
│   │   └── migrations/
│   ├── reviews/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py (для API)
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── admin.py
│   │   └── migrations/
│   ├── recommendations/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py (для API)
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── migrations/
│   └── core/
│       ├── models.py (базовые модели)
│       ├── permissions.py
│       ├── pagination.py
│       └── exceptions.py
├── scraping/
│   ├── spiders/
│   ├── pipelines.py
│   ├── settings.py
│   └── items.py
├── templates/
│   ├── base.html
│   ├── books/
│   │   ├── list.html
│   │   ├── detail.html
│   │   └── search.html
│   ├── users/
│   │   ├── profile.html
│   │   ├── login.html
│   │   └── register.html
│   ├── reviews/
│   └── includes/
│       ├── header.html
│       ├── footer.html
│       └── book_card.html
├── static/
│   ├── css/
│   │   ├── main.css
│   │   └── components/
│   ├── js/
│   │   ├── main.js
│   │   └── api.js (для AJAX)
│   └── images/
├── media/
│   ├── covers/
│   └── avatars/
├── bot/
│   ├── handlers/
│   │   ├── commands.py
│   │   ├── callbacks.py
│   │   └── messages.py
│   ├── services/
│   │   ├── api_client.py
│   │   ├── keyboard.py
│   │   └── messages.py
│   ├── middlewares/
│   └── requirements.txt
├── fixtures/ (начальные данные)
├── tests/
│   ├── test_books.py
│   ├── test_users.py
│   └── test_reviews.py
├── database/
│   └── init.sql (начальная настройка БД)
├── nginx/
│   ├── nginx.conf
│   └── Dockerfile
├── docker-compose.yml
├── docker-compose.prod.yml
├── Dockerfile.app
├── Dockerfile.bot
├── requirements.txt
├── manage.py
├── .env.example
├── .gitignore
└── README.md
```

### Дополнительные улучшения:

1. **Аналитика:** отслеживание популярных запросов, книг
2. **API для мобильных приложений**
3. **Email-уведомления о новых рекомендациях**
4. **Экспорт/импорт списков книг**
5. **Интеграция с API Amazon Books, Google Books**
