FROM python:3.13-slim

# Устанавливаем переменные окружения
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Создаем рабочую директорию
WORKDIR /app

# Устанавливаем системные зависимости
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем Python зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код бота
COPY . .

# Создаем пользователя
RUN groupadd -r bot && useradd -r -g bot bot

# Изменяем владельца директории
RUN chown -R bot:bot /app

# Переключаемся на пользователя bot
USER bot

# Открываем порт (если понадобится)
EXPOSE 8000

# Запускаем бота
CMD ["python", "main.py"]