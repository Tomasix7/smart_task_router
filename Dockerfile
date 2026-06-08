# syntax=docker/dockerfile:1

# Указываем платформу, иначе Heroku пишет "unsupported"
FROM --platform=linux/amd64 python:3.11-slim AS builder

# Устанавливаем системные зависимости для сборки Python-пакетов
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Копируем зависимости
COPY requirements.txt .

# Устанавливаем зависимости в системный Python (не --user)
RUN pip install --no-cache-dir -r requirements.txt


# --- Финальный образ ---
FROM --platform=linux/amd64 python:3.11-slim

WORKDIR /app

# Копируем зависимости
COPY --from=builder /usr/local /usr/local

# Копируем файлы приложения
COPY agent.py agent_helper.py telegram_bot.py ./

# Команда по умолчанию
CMD ["python", "telegram_bot.py"]
