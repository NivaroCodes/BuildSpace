""" BuildSpace Bot - DEVELOPMENT GUIDE Руководство по расширению и развитию бота
"""

# 📚 РАСШИРЕНИЕ БОТА

## 1. Добавление новых ролей

Отредактируйте `config.py` и добавьте роль в словарь `ROLES`:

```python
"frontend_developer": {
    "name": "🎨 Frontend Developer",
    "description": "Разработчик фронтенда - создающий пользовательские интерфейсы",
    "emoji": "🎨",
    "benefits": [
        "🎨 Доступ к дизайн ресурсам",
        "⚛️ React/Vue/Angular гайды",
        "🔧 UI Component library",
        "👥 Команда фронтенд разработчиков"
    ]
}
```

## 2. Добавление новых команд

В `bot_production.py` добавьте обработчик команды:

```python
async def my_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик моей команды"""
    await update.message.reply_text("Ответ на команду")

# В функции main() добавьте:
application.add_handler(CommandHandler("mycommand", my_command))
```

## 3. Добавление кнопок в меню

Создайте новый обработчик callback-кнопок:

```python
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    # Ваш код здесь

# В main():
application.add_handler(CallbackQueryHandler(button_handler, pattern=r"^button_"))
```

## 4. Сохранение дополнительных данных в БД

Добавьте новую таблицу в `database.py`:

```python
def init_database() -> None:
    # ... существующий код ...
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS my_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            data TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
```

## 5. Интеграция с внешними сервисами

### Пример: Отправка данных в Google Sheets

```python
import gspread
from google.oauth2.service_account import Credentials

def update_sheet(roles_data):
    scope = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file('credentials.json', scopes=scope)
    client = gspread.authorize(creds)
    sheet = client.open("BuildSpace").sheet1
    sheet.append_row(roles_data)
```

## 6. Добавление авторизации с ролями

```python
def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

async def protected_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Доступ запрещен")
        return
    # Защищенный код
```

## 7. Автоматизация каналов

После выбора ролей автоматически добавлять пользователей в каналы:

```python
ROLE_TO_CHANNEL = {
    "developer": "@developers_channel",
    "designer": "@designers_channel",
    "marketer": "@marketing_channel",
}

async def auto_add_to_channel(user_id: int, roles: List[str], context: ContextTypes.DEFAULT_TYPE):
    for role in roles:
        if role in ROLE_TO_CHANNEL:
            channel = ROLE_TO_CHANNEL[role]
            # Логика добавления пользователя в канал
```

## 8. Коды приглашения

```python
import secrets

def generate_invite_code() -> str:
    return secrets.token_urlsafe(8)

def validate_invite_code(code: str) -> bool:
    # Проверка в базе данных
    pass
```

---

# 🧪 ТЕСТИРОВАНИЕ

## Локальное тестирование

```bash
# Установка тестовых зависимостей
pip install pytest pytest-asyncio

# Создание tests/test_bot.py
# Запуск тестов
pytest tests/
```

## Пример теста

```python
import pytest
from bot_production import *

@pytest.mark.asyncio
async def test_welcome_message():
    # Тестирование приветствия
    pass
```

---

# 🐛 ОТЛАДКА

## Включение Debug режима

Добавьте в `.env`:

```
DEBUG=True
```

В `bot_production.py`:

```python
DEBUG = os.getenv("DEBUG", "False") == "True"

if DEBUG:
    logging.getLogger().setLevel(logging.DEBUG)
```

## Логирование

```python
# Всегда логируйте важные события
logger.info(f"User {user_id} selected role {role_key}")
logger.error(f"Failed to process user {user_id}: {error}")
logger.debug(f"Debug info: {debug_data}")
```

---

# 📊 АНАЛИТИКА

Примеры метрик для отслеживания:

```python
def get_analytics():
    stats = {
        "total_users": get_user_count(),
        "new_users_today": get_new_users_today(),
        "roles_distribution": get_role_stats(),
        "avg_roles_per_user": get_avg_roles(),
        "most_popular_role": get_most_popular_role(),
    }
    return stats
```

---

# 🎨 КАСТОМИЗАЦИЯ

## Изменение сообщений

Все сообщения находятся в `config.py`. Отредактируйте переменные:

```python
WELCOME_MESSAGE = "Ваше сообщение здесь"
ROLES_MESSAGE = "Информация о ролях"
```

## Изменение стилей кнопок

```python
button = InlineKeyboardButton(
    text=f"{emoji} {role_name}",  # Смените текст
    callback_data=f"role_{role_key}"
)
```

---

# 🚀 ПРОИЗВОДИТЕЛЬНОСТЬ

## Оптимизация запросов

```python
# Плохо
for user in all_users:
    get_user_roles(user.id)  # N+1 проблема

# Хорошо
all_roles = get_all_roles_batch()  # Один запрос на все
```

## Кэширование

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_roles(user_id: int) -> List[str]:
    return get_user_roles(user_id)
```

---

# 📄 СТРУКТУРА КОДА

```
buildspace-bot/
├── bot_production.py      # Основной файл бота
├── bot.py                 # Альтернативная версия (без БД)
├── config.py             # Конфигурация и константы
├── database.py           # Работа с БД
├── requirements.txt      # Зависимости
├── .env.example         # Шаблон переменных
├── README.md            # Основная документация
├── DEPLOYMENT.md        # Гайд по развертыванию
├── Dockerfile           # Docker конфигурация
├── docker-compose.yml   # Docker compose
├── Procfile             # Heroku конфигурация
├── start.sh             # Быстрый старт (Linux/Mac)
├── start.bat            # Быстрый старт (Windows)
└── logs/                # Логи (создается автоматически)
```

---

# 💡 BEST PRACTICES

1. **Коммитирование**: Использте осмысленные сообщения коммитов

   ```bash
   git commit -m "Add new role system"
   ```

2. **Версионирование**: Следуйте semantic versioning
   - v0.1.0 - Beta
   - v1.0.0 - Production
   - v1.1.0 - Новые фичи

3. **Тестирование**: Всегда тестируйте перед продакшеном

4. **Документация**: Обновляйте README при добавлении новых фич

5. **Безопасность**: Никогда не коммитьте токены и секреты

---

# 🔄 ОБНОВЛЕНИЕ

Обновление python-telegram-bot:

```bash
pip install --upgrade python-telegram-bot
```

Проверка на новые версии:

```bash
pip list --outdated
```

---

# 📞 ПОДДЕРЖКА И ОБРАТНАЯ СВЯЗЬ

- Документация:
  [python-telegram-bot docs](https://python-telegram-bot.readthedocs.io/)
- Telegram API: [Telegram Bot API](https://core.telegram.org/bots/api)
- Issues: Создавайте issue на GitHub

---

**Happy coding! 🚀**
