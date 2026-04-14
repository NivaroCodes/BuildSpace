"""
BuildSpace Community Bot - Production Version
Основной файл бота с поддержкой базы данных
"""

import os
import logging
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ChatMemberHandler,
    ContextTypes,
)
from telegram.constants import ChatMemberStatus

from config import ROLES, WELCOME_MESSAGE, ROLES_MESSAGE, SINGLE_ROLE_SELECTED, MULTIPLE_ROLES_INFO, ALL_ROLES_SELECTED, ADMIN_COMMANDS_HELP
from database import (
    init_database,
    add_user,
    add_user_role,
    remove_user_role,
    get_user_roles,
    has_user_role,
    get_role_stats,
    get_user_count,
    log_action
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('buildspace_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

raw_group_id = os.getenv("GROUP_CHAT_ID", "0")
try:
    GROUP_CHAT_ID = int(raw_group_id)
except ValueError:
    logger.warning(f"В .env указан неверный GROUP_CHAT_ID: '{raw_group_id}'. Использую 0.")
    GROUP_CHAT_ID = 0

ADMIN_IDS = []
if os.getenv("ADMIN_IDS"):
    for aid in os.getenv("ADMIN_IDS").split(","):
        try:
            ADMIN_IDS.append(int(aid.strip()))
        except ValueError:
            logger.warning(f"Пропуск некорректного ADMIN_ID: '{aid}'")

if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN is not set!")
    exit(1)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    user = update.effective_user
    add_user(user.id, user.username, user.first_name, user.last_name)
    log_action(user.id, "start_command", f"User {user.username} started bot")

    await update.message.reply_text(
        "👋 Привет! Я BuildSpace Bot.\n"
        "Используй /help чтобы увидеть все команды."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    user = update.effective_user

    if user.id in ADMIN_IDS:
        await update.message.reply_text(ADMIN_COMMANDS_HELP)
    else:
        await update.message.reply_text(
            "📚 **СПРАВКА**\n\n"
            "Я помогу тебе выбрать роль в сообществе BuildSpace!\n\n"
            "Используй /getroles чтобы выбрать или изменить роли."
        )


async def new_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик новых членов в группе.
    Отправляет приветствие и меню выбора ролей
    """
    chat_member_update = update.chat_member

    # Проверяем, что пользователь именно вступил (был LEFT или BANNED)
    if chat_member_update.old_chat_member.status not in [
        ChatMemberStatus.LEFT,
        ChatMemberStatus.BANNED
    ] or chat_member_update.new_chat_member.status not in [
        ChatMemberStatus.MEMBER,
        ChatMemberStatus.RESTRICTED
    ]:
        return

    # Проверяем что это не бот
    if chat_member_update.new_chat_member.user.is_bot:
        logger.info(f"Bot {chat_member_update.new_chat_member.user.username} joined")
        return

    new_member = chat_member_update.new_chat_member.user
    logger.info(f"New member: {new_member.username} ({new_member.id})")

    # Сохраняем пользователя
    add_user(new_member.id, new_member.username, new_member.first_name, new_member.last_name)
    log_action(new_member.id, "joined_group", f"User joined group")

    # Отправляем приветствие в группу
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=WELCOME_MESSAGE,
        parse_mode="Markdown"
    )

    # Отправляем меню ролей (в личное сообщение)
    try:
        await send_roles_menu(new_member.id, context)
    except Exception as e:
        logger.error(f"Cannot send DM to {new_member.id}: {e}")


async def send_roles_menu(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет меню выбора ролей пользователю"""

    # Создаем кнопки для каждой роли
    keyboard = []
    user_roles = get_user_roles(user_id)

    for role_key, role_data in ROLES.items():
        # Если роль выбрана, добавляем галочку
        status = "✅" if role_key in user_roles else "⭕"
        button = InlineKeyboardButton(
            text=f"{status} {role_data['emoji']} {role_data['name']}",
            callback_data=f"role_{role_key}"
        )
        keyboard.append([button])

    # Добавляем кнопку "Готово"
    keyboard.append([InlineKeyboardButton(text="✔️ Готово", callback_data="done_roles")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    message_text = ROLES_MESSAGE

    # Добавляем информацию о текущих выборах
    if user_roles:
        message_text += "\n\n📝 **Твои текущие роли:**\n" + "\n".join(
            f"✅ {ROLES[r]['emoji']} {ROLES[r]['name']}" for r in user_roles
        )

    try:
        await context.bot.send_message(
            chat_id=user_id,
            text=message_text,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Cannot send message to {user_id}: {e}")


async def getroles(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Команда для получения меню выбора ролей"""
    user = update.effective_user
    add_user(user.id, user.username, user.first_name, user.last_name)
    await send_roles_menu(user.id, context)


async def role_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик нажатия на кнопку роли"""
    query = update.callback_query
    user_id = query.from_user.id
    role_key = query.data.replace("role_", "")

    if role_key not in ROLES:
        await query.answer("❌ Неизвестная роль", show_alert=True)
        return

    # Проверяем есть ли роль
    if has_user_role(user_id, role_key):
        remove_user_role(user_id, role_key)
        action = "удалил"
    else:
        add_user_role(user_id, role_key)
        action = "выбрал"
        log_action(user_id, "role_selected", role_key)

    role_name = ROLES[role_key]['name']
    emoji = ROLES[role_key]['emoji']

    # Обновляем сообщение
    user_roles = get_user_roles(user_id)
    if user_roles:
        status_text = "\n\n📝 **Твои выбранные роли:**\n" + "\n".join(
            f"✅ {ROLES[r]['emoji']} {ROLES[r]['name']}" for r in user_roles
        )
    else:
        status_text = "\n\n❌ Роли не выбраны"

    new_text = ROLES_MESSAGE + status_text

    try:
        await query.edit_message_text(
            text=new_text,
            reply_markup=query.message.reply_markup,
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Cannot edit message: {e}")

    await query.answer(f"{action} роль: {role_name}", show_alert=False)


async def done_roles_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик нажатия кнопки 'Готово'"""
    query = update.callback_query
    user_id = query.from_user.id
    user_name = query.from_user.first_name or query.from_user.username or "Пользователь"

    user_roles = get_user_roles(user_id)

    if not user_roles:
        await query.answer("⚠️ Выбери хотя бы одну роль!", show_alert=True)
        return

    roles_list = "\n".join(
        f"✅ {ROLES[role_key]['emoji']} {ROLES[role_key]['name']}\n   {ROLES[role_key]['description']}"
        for role_key in user_roles
    )

    completion_text = ALL_ROLES_SELECTED.format(roles_list=roles_list)

    # Удаляем клавиатуру и показываем итоговое сообщение
    await query.edit_message_text(
        text=completion_text,
        parse_mode="Markdown"
    )

    await query.answer("✅ Роли сохранены!", show_alert=False)
    log_action(user_id, "roles_completed", ", ".join(user_roles))
    logger.info(f"User {user_name} ({user_id}) selected roles: {user_roles}")


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /stats"""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ У тебя нет доступа к этой команде")
        return

    stats_data = get_role_stats()
    total_users = stats_data["total_users"]
    role_counts = stats_data["role_counts"]

    if total_users == 0:
        await update.message.reply_text("📊 Пока нет выбранных ролей")
        return

    stats_text = f"📊 **СТАТИСТИКА BUILDSPACE**\n\n👥 Всего участников с ролями: {total_users}\n"
    stats_text += f"👤 Всего участников в группе: {get_user_count()}\n\n"
    stats_text += "**По ролям:**\n"

    for role_key, count in sorted(role_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_users * 100) if total_users > 0 else 0
        bar_length = int(percentage / 5)
        bar = "█" * bar_length + "░" * (20 - bar_length)
        stats_text += f"{ROLES[role_key]['emoji']} {ROLES[role_key]['name']}: {count} ({percentage:.1f}%)\n   {bar}\n"

    await update.message.reply_text(stats_text, parse_mode="Markdown")


async def announce(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /announce"""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ У тебя нет доступа к этой команде")
        return

    if not context.args:
        await update.message.reply_text("📢 Использование: /announce <сообщение>")
        return

    announcement = " ".join(context.args)

    if GROUP_CHAT_ID:
        try:
            await context.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=f"📢 **ОБЪЯВЛЕНИЕ**\n\n{announcement}",
                parse_mode="Markdown"
            )
            await update.message.reply_text("✅ Объявление отправлено!")
            log_action(update.effective_user.id, "announcement_sent", announcement[:100])
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при отправке: {e}")
    else:
        await update.message.reply_text("❌ GROUP_CHAT_ID не настроен")


async def set_roles_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /set_roles_message"""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ У тебя нет доступа к этой команде")
        return

    if GROUP_CHAT_ID:
        try:
            await context.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=WELCOME_MESSAGE,
                parse_mode="Markdown"
            )
            await context.bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=ROLES_MESSAGE,
                parse_mode="Markdown"
            )
            await send_roles_menu(GROUP_CHAT_ID, context)
            await update.message.reply_text("✅ Меню ролей отправлено в группу!")
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка: {e}")
    else:
        await update.message.reply_text("❌ GROUP_CHAT_ID не настроен")


def main() -> None:
    """Запуск бота"""

    # Инициализируем базу данных
    init_database()

    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()

    # Обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("getroles", getroles))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("announce", announce))
    application.add_handler(CommandHandler("set_roles_message", set_roles_message))

    # Обработчик новых членов
    application.add_handler(ChatMemberHandler(new_chat_member, ChatMemberHandler.CHAT_MEMBER))

    # Обработчики callback-кнопок
    application.add_handler(CallbackQueryHandler(role_button_handler, pattern=r"^role_"))
    application.add_handler(CallbackQueryHandler(done_roles_handler, pattern=r"^done_roles$"))

    # Запускаем бота
    logger.info("================================================")
    logger.info("🚀 BuildSpace Community Bot started successfully")
    logger.info(f"📊 Admin IDs: {ADMIN_IDS}")
    logger.info(f"👥 Group Chat ID: {GROUP_CHAT_ID}")
    logger.info("================================================")
    
    # Явно указываем, что боту нужно получать обновления о статусе участников чата
    application.run_polling(allowed_updates=[
        "message",
        "callback_query",
        "chat_member",
        "my_chat_member"
    ])


if __name__ == "__main__":
    main()
