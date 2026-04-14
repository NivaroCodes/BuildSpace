# 🎯 QUICK START CHECKLIST

## ✅ Подготовка (5 минут)

- [ ] Создать бота в @BotFather получить TOKEN
- [ ] Добавить бота в вашу Telegram группу
- [ ] Сделать бота администратором в группе
- [ ] Получить GROUP_CHAT_ID вашей группы
- [ ] Получить ваш ADMIN_ID (отправить /start боту @userinfobot)

## 📦 Установка (5 минут)

```bash
# Клонируем или скачиваем проект
cd buildspace-bot

# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh
```

## ⚙️ Конфигурация (2 минуты)

1. Открыть `.env` файл:

```env
TELEGRAM_BOT_TOKEN=110201543:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw
GROUP_CHAT_ID=-1001234567890
ADMIN_IDS=123456789
```

2. Сохранить файл

## 🚀 Запуск (1 минута)

```bash
python bot.py
# или
python main.py
```

Должны увидеть:

```
================================================
🚀 BuildSpace Community Bot started successfully
📊 Admin IDs: [123456789]
👥 Group Chat ID: -1001234567890
================================================
```

## 🧪 Тестирование (5 минут)

1. Добавить нового пользователя в группу - получит приветствие
2. Нажать на кнопку роли - выбирается роль
3. Нажать "Готово" - сохраняются роли
4. Отправить `/stats` (админу) - видите статистику

## ✨ Проверка статуса

```bash
# Проверить логи
tail buildspace_bot.log

# Проверить БД
sqlite3 buildspace_bot.db "SELECT COUNT(*) FROM users;"
```

---

# 📱 ADMIN КОМАНДЫ

| Команда              | Описание                 |
| -------------------- | ------------------------ |
| `/stats`             | Статистика ролей         |
| `/announce <текст>`  | Объявление в группу      |
| `/set_roles_message` | Заново отправить меню    |
| `/getroles`          | Меню выбора ролей (в ЛС) |
| `/help`              | Справка                  |

Примеры:

```bash
/announce Приветствуем новых членов!
/stats
```

---

# 🚨 ПРОБЛЕМЫ И РЕШЕНИЯ

### Бот не отвечает новым пользователям

✅ **Решение:**

1. Убедитесь бот администратор в группе
2. Проверьте GROUP_CHAT_ID правильный
3. Перезапустите бота

### Ошибка: "TELEGRAM_BOT_TOKEN required"

✅ **Решение:**

1. Создайте .env файл из .env.example
2. Добавьте правильный TOKEN
3. Перезапустите бота

### DATABASE LOCKED ошибка

✅ **Решение:**

```bash
# Остановите бота
# Удалите БД
rm buildspace_bot.db
# Запустите заново
python bot.py
```

### Не видно админ команд

✅ **Решение:**

1. Проверьте ваш ID в ADMIN_IDS в .env
2. Получите свой ID от @userinfobot
3. Перезапустите бота

---

# 📊 СТРУКТУРА ДАННЫХ

## Пользователи, которые выбрали роли:

```sql
SELECT user_id, username, COUNT(*) as roles_count
FROM users u
JOIN user_roles ur ON u.user_id = ur.user_id
GROUP BY u.user_id
ORDER BY roles_count DESC;
```

## Популярные роли:

```sql
SELECT role_key, COUNT(*) as count
FROM user_roles
GROUP BY role_key
ORDER BY count DESC;
```

---

# 🔧 УПРАВЛЕНИЕ РОЛЯМИ

## Добавить новую роль (в config.py):

```python
"backend_developer": {
    "name": "🖥️ Backend Developer",
    "description": "Разработчик бекенда",
    "emoji": "🖥️",
    "benefits": ["Доступ к API гайдам", "Node.js/Python ресурсы"]
}
```

## Изменить описание роли (в config.py):

```python
"developer": {
    "name": "💻 Developer",
    "description": "НОВОЕ ОПИСАНИЕ",  # ← Измените здесь
    ...
}
```

## Удалить роль:

1. Удалите объект из ROLES словаря в config.py
2. Перезапустите бота

---

# 📈 РАСШИРЕНИЕ ФУНКЦИОНАЛЬНОСТИ

### Добавить новую команду:

```python
# В bot.py

async def myrole(message: types.Message) -> None:
    """Показать мою роль"""
    user_id = message.from_user.id
    roles = get_user_roles(user_id)
    text = "Твои роли:\n" + "\n".join(f"✅ {ROLES[r]['name']}" for r in roles)
    await message.answer(text)

# Зарегистрировать в router:
router.message.register(myrole, Command("myrole"))
```

### Добавить реакцию на сообщение:

```python
# Обработчик для любого сообщения
async def message_handler(message: types.Message) -> None:
    if "привет" in message.text.lower():
        await message.answer("👋 Привет!")

# Зарегистрировать в router:
router.message.register(message_handler, F.text.lower().contains("привет"))
```

---

# 🔐 БЕЗОПАСНОСТЬ ПЕРЕД ПРОДАКШЕНОМ

- [ ] `.env` файл в `.gitignore`
- [ ] Токен хранится в переменных окружения, не в коде
- [ ] Используется HTTPS для веб-запросов
- [ ] Регулярно обновляются зависимости
- [ ] Логируются все события для аудита
- [ ] Резервные копии БД

---

# 📚 ПОЛЕЗНЫЕ КОМАНДЫ

```bash
# Просмотр логов в реальном времени
tail -f buildspace_bot.log

# Проверка БД
sqlite3 buildspace_bot.db ".tables"

# Остановка процесса
pkill -f "python bot.py"

# Перезапуск
sudo systemctl restart buildspace-bot

# Docker логи
docker logs -f buildspace-bot
```

---

# 🎉 ВСЕ ГОТОВО!

Ваш Telegram бот BuildSpace полностью готов к использованию.

## Что дальше:

1. ✅ Проверьте что все работает локально
2. 🚀 Разверните на сервер (DEPLOYMENT.md)
3. 📊 Мониторьте статистику (/stats)
4. 🎨 Кастомизируйте под свои нужды (DEVELOPMENT.md)

---

**Удачи с BuildSpace! 🚀**

По вопросам:

- 📖 README.md - основная информация
- 🚀 DEPLOYMENT.md - как запустить в продакшене
- 🔧 DEVELOPMENT.md - как расширять функциональность
