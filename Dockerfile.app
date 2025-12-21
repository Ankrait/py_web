# Этап сборки
FROM python:3.13-slim as builder

# Устанавливаем переменные окружения
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Устанавливаем системные зависимости
RUN apt-get update \
    && apt-get install -y \
        build-essential \
        libpq-dev \
        gettext \
        curl \
        chromium \
        chromium-driver \
        libjpeg-dev \
        libpng-dev \
        libfreetype6-dev \
        liblcms2-dev \
        libopenjp2-7-dev \
        libtiff5-dev \
        tk-dev \
        tcl-dev \
        zlib1g-dev \
        libwebp-dev \
    && rm -rf /var/lib/apt/lists/*

# Создаем рабочую директорию
WORKDIR /app

# Устанавливаем Python зависимости
COPY requirements.txt .
# Сначала устанавливаем Pillow отдельно с нужными флагами
RUN pip install --no-cache-dir --global-option=build_ext --global-option="-I/usr/include" --global-option="-L/usr/lib" Pillow==10.4.0
# Затем остальные зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Этап финального образа
FROM python:3.13-slim

# Устанавливаем переменные окружения
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Создаем пользователя
RUN groupadd -r django && useradd -r -g django django

# Создаем рабочую директорию
WORKDIR /app

# Копируем Python зависимости из builder
COPY --from=builder /root/.local /root/.local

# Копируем код проекта
COPY --chown=django:django . .

# Создаем необходимые директории
RUN mkdir -p /app/static_collected /app/media /app/logs \
    && chown -R django:django /app

# Переключаемся на пользователя django
USER django

# Собираем статику
RUN python manage.py collectstatic --noinput

# Открываем порт
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

# Запускаем приложение
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]