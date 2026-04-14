# 🚀 DEPLOYMENT GUIDE

## BuildSpace Bot - Развертывание в Production

Выбери способ развертывания в зависимости от твоих нужд.

---

## 📌 Способ 1: Docker (Рекомендуется)

### Требования:

- Docker установлен
- Docker Compose (опционально)

### Шаги:

1. **Подготовка .env файла**

```bash
cp .env.example .env
# Отредактируйте .env со своими значениями
```

2. **Запуск с Docker Compose (ПРОЩЕ)**

```bash
docker-compose up -d
```

3. **Или запуск вручную**

```bash
# Сборка образа
docker build -t buildspace-bot .

# Запуск контейнера
docker run -d --name buildspace-bot \
  --env-file .env \
  -v $(pwd)/buildspace_bot.db:/app/buildspace_bot.db \
  -v $(pwd)/logs:/app/logs \
  buildspace-bot
```

4. **Проверка логов**

```bash
docker logs -f buildspace-bot
```

5. **Остановка бота**

```bash
docker-compose down
# или
docker stop buildspace-bot
docker rm buildspace-bot
```

---

## 📌 Способ 2: Linux VPS (Systemd)

### Требования:

- Linux сервер (Ubuntu 20.04+)
- Доступ SSH
- Python 3.9+

### Шаги:

1. **Подключение к серверу**

```bash
ssh username@your_server_ip
```

2. **Установка зависимостей**

```bash
sudo apt update
sudo apt install -y python3 python3-pip git
```

3. **Клонирование репозитория**

```bash
cd /opt
sudo git clone https://github.com/yourusername/buildspace-bot.git
cd buildspace-bot
sudo chown -R $USER:$USER /opt/buildspace-bot
```

4. **Установка Python зависимостей**

```bash
pip3 install -r requirements.txt
```

5. **Создание .env файла**

```bash
cp .env.example .env
nano .env  # отредактируйте своими значениями
```

6. **Создание systemd сервиса**

```bash
sudo nano /etc/systemd/system/buildspace-bot.service
```

Вставьте следующее содержимое:

```ini
[Unit]
Description=BuildSpace Community Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/buildspace-bot
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=/opt/buildspace-bot/.env
ExecStart=/usr/bin/python3 /opt/buildspace-bot/bot_production.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

7. **Активация сервиса**

```bash
sudo systemctl daemon-reload
sudo systemctl enable buildspace-bot
sudo systemctl start buildspace-bot
```

8. **Проверка статуса**

```bash
sudo systemctl status buildspace-bot
sudo journalctl -u buildspace-bot -f  # просмотр логов
```

9. **Полезные команды**

```bash
# Перезапуск
sudo systemctl restart buildspace-bot

# Остановка
sudo systemctl stop buildspace-bot

# Просмотр последних 50 строк логов
sudo journalctl -u buildspace-bot -n 50

# Follow логам (в реальном времени)
sudo systemctl status buildspace-bot -f
```

---

## 📌 Способ 3: Heroku

### Требования:

- Heroku аккаунт (бесплатный)
- Heroku CLI установлен
- Git

### Шаги:

1. **Логин в Heroku**

```bash
heroku login
```

2. **Создание приложения**

```bash
heroku create buildspace-bot-YOUR_NAME
```

3. **Добавление переменных окружения**

```bash
heroku config:set TELEGRAM_BOT_TOKEN="your_token_here"
heroku config:set GROUP_CHAT_ID="your_group_id"
heroku config:set ADMIN_IDS="your_admin_ids"
```

4. **Создание Procfile** (уже должен быть)

```
worker: python bot_production.py
```

5. **Деплой**

```bash
git push heroku main
```

6. **Запуск dyno**

```bash
heroku ps:scale worker=1
```

7. **Просмотр логов**

```bash
heroku logs --tail
```

8. **Остановка**

```bash
heroku ps:scale worker=0
```

---

## 📌 Способ 4: Railway.app (РЕКОМЕНДУЕТСЯ для новичков)

### Требования:

- Railway.app аккаунт
- GitHub репозиторий

### Шаги:

1. **Перейти на [Railway.app](https://railway.app/)**

2. **Нажать "New Project"**

3. **Выбрать "Deploy from GitHub" и выбрать твой репозиторий**

4. **Добавить переменные окружения:**
   - TELEGRAM_BOT_TOKEN
   - GROUP_CHAT_ID
   - ADMIN_IDS

5. **Railway автоматически разворачивает когда видит Dockerfile**

6. **Просмотр логов в Railway dashboard**

---

## 📌 Способ 5: PythonAnywhere

### Требования:

- PythonAnywhere аккаунт (бесплатный)

### Шаги:

1. **Создать аккаунт на [PythonAnywhere](https://www.pythonanywhere.com/)**

2. **Загрузить файлы**
   - Используйте файловый менеджер или Git

3. **Создать konsole и установить зависимости**

```bash
pip install -r requirements.txt
```

4. **Создать новый URL worker в "Web" > "Always-on tasks"**

```bash
python /home/username/buildspace-bot/bot_production.py
```

5. **Запустить задачу**

---

## ⚙️ ПРОВЕРКИ ПЕРЕД DEPLOY

Перед развертыванием убедитесь:

- [ ] `.env` файл создан и заполнен
- [ ] `.env` файл добавлен в `.gitignore`
- [ ] `TELEGRAM_BOT_TOKEN` верный (от @BotFather)
- [ ] `GROUP_CHAT_ID` верный (для приватных групп используйте отрицательное
      число)
- [ ] Бот добавлен как администратор в группу
- [ ] `requirements.txt` содержит все зависимости
- [ ] База данных (если локальна) не содержит чувствительных данных

---

## 🔍 TROUBLESHOOTING

### Проблема: Бот не запускается

**Решение:**

```bash
# Проверьте логи
docker logs buildspace-bot
# или
sudo journalctl -u buildspace-bot -f
```

### Проблема: Бот подключилась но ничего не происходит

**Решение:**

1. Убедитесь что бот - администратор в группе
2. Проверьте что правильный GROUP_CHAT_ID
3. Отправьте тестовое сообщение в группу

### Проблема: "TELEGRAM_BOT_TOKEN not set"

**Решение:**

1. Проверьте что `.env` файл создан
2. Проверьте что переменная окружения загружена

```bash
# Linux/Mac
echo $TELEGRAM_BOT_TOKEN

# Windows
echo %TELEGRAM_BOT_TOKEN%
```

### Проблема: Ошибка подключения к базе данных

**Решение:**

```bash
# Если используете Docker
docker exec buildspace-bot rm buildspace_bot.db
docker restart buildspace-bot

# Если Linux VPS
rm buildspace_bot.db
sudo systemctl restart buildspace-bot
```

---

## 📊 МОНИТОРИНГ

### Рекомендуемые инструменты:

1. **Uptime Robot** - мониторинг доступности (бесплатно)
2. **Sentry** - отслеживание ошибок (для production)
3. **Prometheus** - метрики (продвинутое)

### Базовая настройка Uptime Robot:

1. Перейти на [Uptime Robot](https://uptimerobot.com/)
2. Добавить HTTP(S) check для вашего сервера
3. Интервал: 5 минут
4. Получать уведомления по email если бот недоступен

---

## 🔐 БЕЗОПАСНОСТЬ

При развертывании:

1. **Никогда не коммитьте .env файл**

- Добавьте в `.gitignore`:

```
.env
.env.local
.env.*.local
```

2. **Использование системных переменных**

- На продакшене всегда через системные переменные окружения а не через файлы

3. **Регулярные обновления**

- Обновляйте python-telegram-bot

```bash
pip install --upgrade python-telegram-bot
```

4. **Логи**

- Регулярно проверяйте логи на ошибки
- Удаляйте старые логи чтобы не занимали место

---

## 💡 РЕКОМЕНДАЦИИ

1. **Для начала**: Используйте Docker compose (способ 1) - самый простой
2. **Для production**: Linux VPS + systemd (способ 2) - самый надежный
3. **Для быстрого старта**: Railway.app (способ 4) - удобный GUI
4. **Бесплатный вариант**: PythonAnywhere (способ 5) - всегда-включено

---

## 📞 ПОДДЕРЖКА

Если что-то не работает:

1. Проверьте логи
2. Убедитесь что все переменные окружения установлены
3. Перезапустите бот
4. Если ничего не помогает - создайте issue на GitHub

**Happy Deploying! 🚀**
