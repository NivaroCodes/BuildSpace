FROM python:3.11-slim

WORKDIR /app

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Копируем requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем все файлы бота
COPY . .

# Создаем директорию для логов
RUN mkdir -p /app/logs

# Запускаем production версию бота
CMD ["python", "bot_production.py"]
