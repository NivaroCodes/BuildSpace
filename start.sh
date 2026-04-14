#!/bin/bash

# BuildSpace Bot - Быстрый старт
# Этот скрипт устанавливает зависимости и запускает бота

echo "🚀 BuildSpace Bot - Быстрый старт"
echo "=================================="

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Пожалуйста установите Python 3.9+"
    exit 1
fi

echo "✅ Python $(python3 --version) найден"

# Проверка .env файла
if [ ! -f ".env" ]; then
    echo "⚠️  .env файл не найден"
    echo "Копирую .env.example в .env"
    cp .env.example .env
    echo "📝 Пожалуйста отредактируйте .env файл с вашими значениями"
    echo "   TELEGRAM_BOT_TOKEN=ваш_токен_здесь"
    echo "   GROUP_CHAT_ID=ваш_chat_id_здесь"
    echo "   ADMIN_IDS=ваш_id_здесь"
    exit 1
fi

# Создание виртуального окружения если его нет
if [ ! -d "venv" ]; then
    echo "📦 Создаю виртуальное окружение..."
    python3 -m venv venv
fi

# Активация виртуального окружения
echo "🔄 Активирую виртуальное окружение..."
source venv/bin/activate

# Установка зависимостей
echo "📥 Устанавливаю зависимости..."
pip install -r requirements.txt

# Запуск бота
echo ""
echo "🎉 Все готово! Запускаю бота..."
echo ""
python bot_production.py
