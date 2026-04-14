# BuildSpace Community Bot 🚀

Полнофункциональный Telegram бот для управления ролями и приветствия новых
членов в вашей community группе разработчиков.

## 🎯 Функциональность

### ✨ Основные возможности

1. **Автоматическое приветствие новых членов** - бот отправляет информационное
   сообщение при присоединении к группе
2. **Система ролей** - 8 предопределённых ролей с подробным описанием
3. **Выбор ролей** - пользователи выбирают свои роли через inline кнопки
4. **Admin команды** - управление объявлениями и статистикой

### 📋 Доступные роли

| Роль                 | Описание                                          |
| -------------------- | ------------------------------------------------- |
| 💻 Developer         | Разработчик - активно разрабатывающий проекты     |
| 🎨 Designer          | Дизайнер - создающий визуальные решения           |
| 📊 Project Manager   | Управляющий проектами - организатор и координатор |
| 📢 Marketer          | Маркетолог - промывающий проекты                  |
| 📈 Analyst           | Аналитик - исследующий данные                     |
| 🎓 Student           | Студент - учащийся в tech                         |
| 💰 Investor          | Инвестор - поддерживающий проекты                 |
| 🤝 Community Manager | Менеджер сообщества - создающий атмосферу         |

## 🚀 Быстрый старт

### Требования

- Python 3.9+
- Telegram аккаунт и группа
- BotFather для создания бота

### 1️⃣ Создание бота в Telegram

1. Откройте Telegram и найдите **@BotFather**
2. Отправьте команду `/newbot`
3. Следуйте инструкциям:
   - Придумайте имя: `BuildSpace Bot`
   - Установите username: `buildspace_dev_bot` (или свой)
4. Скопируйте полученный **TOKEN**

### 2️⃣ Получение GROUP_CHAT_ID

**Способ 1:** Через веб Telegram

1. Откройте [web.telegram.org](https://web.telegram.org)
2. Присоедините бота к вашей группе
3. Отправьте любое сообщение в группу
4. Откройте DevTools (F12) → Console
5. Выполните: `location.href` и посмотрите URL
6. Найдите число после `#` (это ID, но переверните, если приватная группа)

**Способ 2:** Быстро

1. Отправьте `/start` боту @userinfobot
2. Используйте его в группе для поиска информации

### 3️⃣ Установка

```bash
# Клонируем репозиторий
git clone https://github.com/yourusername/buildspace-bot.git
cd buildspace-bot

# Устанавливаем зависимости
pip install -r requirements.txt

# Копируем файл конфигурации
cp .env.example .env

# Редактируем .env и заполняем значения
nano .env  # или используйте свой редактор
```

### 4️⃣ Конфигурация (.env)

```env
TELEGRAM_BOT_TOKEN=110201543:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw
GROUP_CHAT_ID=-1001234567890
ADMIN_IDS=123456789,987654321
```

### 5️⃣ Запуск локально

```bash
python bot.py
```

Вы должны увидеть:

```
INFO:telegram.ext._application:Application started
Bot started!
```

## 📱 Использование

### 👤 Для пользователей

1. **Новый пользователь присоединяется к группе**
   - Получает приветственное сообщение с информацией о BuildSpace
   - Получает меню выбора ролей

2. **Выбор ролей**
   - Нажимает на интересующие роли
   - Видит текущий статус выбранных ролей
   - Нажимает "Готово"

3. **Получение доступа**
   - После выбора получает сообщение о завершении
   - Получает доступ к соответствующим каналам (вы добавляете через админ
     интерфейс)

### 🔧 Admin команды

| Команда                 | Описание                           |
| ----------------------- | ---------------------------------- |
| `/start`                | Справка                            |
| `/help`                 | Все команды                        |
| `/stats`                | Статистика выбранных ролей         |
| `/announce <сообщение>` | Отправить объявление в группу      |
| `/set_roles_message`    | Заново отправить меню выбора ролей |

## 📦 Развертывание в Production

### вариант 1: На Docker

Создайте `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "bot.py"]
```

```bash
docker build -t buildspace-bot .
docker run --env-file .env buildspace-bot
```

### Вариант 2: На VPS (Linux)

```bash
# Подключитесь к серверу
ssh user@your_server.com

# Клонируйте репозиторий
git clone https://github.com/yourusername/buildspace-bot.git
cd buildspace-bot

# Установите зависимости
pip install -r requirements.txt

# Создайте .env файл
nano .env  # заполните значения

# Установите systemd service для автозапуска
sudo nano /etc/systemd/system/buildspace-bot.service
```

Содержимое `buildspace-bot.service`:

```ini
[Unit]
Description=BuildSpace Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/buildspace-bot
EnvironmentFile=/home/ubuntu/buildspace-bot/.env
ExecStart=/usr/bin/python3 /home/ubuntu/buildspace-bot/bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable buildspace-bot
sudo systemctl start buildspace-bot
sudo systemctl status buildspace-bot
```

### Вариант 3: На Heroku

```bash
# Создайте Procfile
echo "worker: python bot.py" > Procfile

# Создайте приложение на Heroku
heroku create buildspace-bot
heroku config:set TELEGRAM_BOT_TOKEN=your_token
heroku config:set GROUP_CHAT_ID=your_group_id
heroku config:set ADMIN_IDS=your_admin_ids

# Задеплойте
git push heroku main
```

## 🔒 Безопасность

- ✅ Храните `.env` файл в `.gitignore`
- ✅ Никогда не коммитьте токены в репозиторий
- ✅ Используйте переменные окружения для всех секретов
- ✅ Ограничивайте админ команды только администраторам

## 📝 Структура файлов

```
buildspace-bot/
├── bot.py                 # Основной файл бота
├── config.py             # Конфигурация (роли, тексты)
├── requirements.txt      # Зависимости
├── .env.example         # Пример переменных окружения
├── .gitignore           # Git ignore
├── README.md            # Этот файл
└── Dockerfile           # Для Docker (опционально)
```

## 🛠 Дополнительная настройка

### Добавление новых ролей

Отредактируйте `config.py` и добавьте в словарь `ROLES`:

```python
"your_role": {
    "name": "🎯 Your Role Name",
    "description": "Description of your role",
    "emoji": "🎯",
    "benefits": [
        "benefit 1",
        "benefit 2",
    ]
}
```

### Изменение приветственного сообщения

Отредактируйте `WELCOME_MESSAGE` в `config.py`.

### Автоматизация каналов

После выбора ролей вы можете автоматически добавлять пользователей в каналы
посредством интеграции с другим ботом или API Telegram.

## 🐛 Troubleshooting

### Бот не подключается

- Проверьте `TELEGRAM_BOT_TOKEN`
- Убедитесь, что интернет доступен

### Не приходят сообщения новым членам

- Убедитесь, что бот - администратор группы
- Проверьте что `GROUP_CHAT_ID` правильный
- Проверьте логи: `Bot started!` должно быть видно

### Admin команды не работают

- Убедитесь, что ваш ID в `ADMIN_IDS`
- Получите свой ID от @userinfobot

## 📚 Полезные ссылки

- [aiogram документация](https://docs.aiogram.dev/)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [BotFather](https://t.me/botfather)
- [@userinfobot](https://t.me/userinfobot) - для получения ID

## 🚀 Что дальше?

Возможные улучшения:

1. Добавить базу данных (PostgreSQL) для сохранения ролей
2. Интеграция с каналами - автоматическое добавление в приватные каналы
3. Расширенная статистика и аналитика
4. Планировщик событий
5. Система репутации/уровней
6. Интеграция с GitHub для опций #developer

## 📄 Лицензия

MIT License

## 💬 Поддержка

Для вопросов и предложений:

- Создайте issue на GitHub
- Свяжитесь с администраторами BuildSpace

---

**Готово к deploy! 🎉**
