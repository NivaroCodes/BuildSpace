import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, Router, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ChatMemberUpdated
from aiogram.enums import ChatMemberStatus
import asyncio

from config import ROLES, ADMIN_COMMANDS_HELP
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

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('buildspace_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GROUP_CHAT_ID = int(os.getenv("GROUP_CHAT_ID", 0)) if os.getenv("GROUP_CHAT_ID") else None
ADMIN_IDS = list(map(int, os.getenv("ADMIN_IDS", "").split(","))) if os.getenv("ADMIN_IDS") else []

if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN is not set!")
    exit(1)


init_database()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()


async def start(message: types.Message) -> None:
    user = message.from_user
    add_user(user.id, user.username, user.first_name, user.last_name)
    log_action(user.id, "start_command", f"User {user.username} started bot")

    await message.answer(
        "👋 Привет! Я BuildSpace Bot.\n"
        "Используй /help чтобы увидеть все команды."
    )


async def get_roles_markup() -> InlineKeyboardMarkup:
    keyboard = []
    role_keys = list(ROLES.keys())
    for i in range(0, len(role_keys), 2):
        row = []
        for key in role_keys[i:i+2]:
            role = ROLES[key]
            row.append(InlineKeyboardButton(
                text=f"{role['emoji']} {role['name']}",
                callback_data=f"request_role_{key}"
            ))
        keyboard.append(row)
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


async def help_command(message: types.Message) -> None:
    user = message.from_user

    if user.id in ADMIN_IDS:
        await message.answer(ADMIN_COMMANDS_HELP)
    else:
        await message.answer(
            "📚 **СПРАВКА**\n\n"
            "Я помогу тебе выбрать роль в сообществе BuildSpace!\n\n"
            "Просто нажми на кнопку с нужной ролью в приветственном сообщении "
            "или используй /getroles.",
            parse_mode="Markdown"
        )


async def send_role_confirmation_request(message: types.Message, user_name: str, role_key: str, role_name: str) -> None:
    try:
        keyboard = [
            [
                InlineKeyboardButton(
                    text="✅ Подтвердить",
                    callback_data=f"approve_role_{message.from_user.id}_{role_key}"
                ),
                InlineKeyboardButton(
                    text="❌ Отклонить",
                    callback_data=f"reject_role_{message.from_user.id}_{role_key}"
                )
            ]
        ]

        reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

        confirmation_text = (
            f"🔔 **Запрос на выдачу роли**\n\n"
            f"👤 Пользователь: @{message.from_user.username or message.from_user.first_name}\n"
            f"🎯 Запрашиваемая роль: {role_name}\n\n"
            f"Администратор, утвердите или отклоните выдачу роли:"
        )

        await bot.send_message(
            chat_id=message.chat.id,
            text=confirmation_text,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Cannot send confirmation request to group: {e}")


async def new_chat_member(update: types.ChatMemberUpdated) -> None:
    if update.new_chat_member.user.is_bot:
        logger.info(f"Bot {update.new_chat_member.user.username} joined")
        return

    old_status = update.old_chat_member.status
    new_status = update.new_chat_member.status

    if old_status == ChatMemberStatus.LEFT and new_status == ChatMemberStatus.MEMBER:
        new_member = update.new_chat_member.user
        logger.info(f"New member: {new_member.username} ({new_member.id})")

        add_user(new_member.id, new_member.username, new_member.first_name, new_member.last_name)
        log_action(new_member.id, "joined_group", "User joined group")

        welcome_text = (
            f"🚀 **Привет, @{new_member.username or new_member.first_name}!**\n\n"
            f"Добро пожаловать в BuildSpace Community!\n\n"
            f"Мы здесь, чтобы делать крутые проекты вместе. "
            f"Выбери свою роль ниже, чтобы мы знали, чем ты занимаешься!\n"
        )

        reply_markup = await get_roles_markup()

        try:
            await bot.send_message(
                chat_id=update.chat.id,
                text=welcome_text,
                reply_markup=reply_markup,
                parse_mode="Markdown"
            )
        except Exception as e:
            logger.error(f"Cannot send welcome message to group: {e}")


async def handle_group_message(message: types.Message) -> None:
    if message.chat.type not in ["group", "supergroup"]:
        return

    if message.from_user.is_bot:
        return

    if message.from_user.id in ADMIN_IDS:
        return


async def user_role_request_handler(query: types.CallbackQuery) -> None:
    role_key = query.data.replace("request_role_", "")
    
    if role_key not in ROLES:
        await query.answer("❌ Ошибка: роль не найдена")
        return

    user = query.from_user
    role_data = ROLES[role_key]
    role_name = role_data["name"]

    add_user(user.id, user.username, user.first_name, user.last_name)

    if has_user_role(user.id, role_key):
        await query.answer(f"⚠️ У тебя уже есть роль {role_name}", show_alert=True)
        return

    user_mention = f"@{user.username}" if user.username else f"[{user.first_name}](tg://user?id={user.id})"
    notification_text = (
        f"🚀 {user_mention} выбрал роль: **{role_name}** {role_data['emoji']}!\n"
        f"⏳ Запрос отправлен администраторам на рассмотрение."
    )
    
    await query.message.answer(notification_text, parse_mode="Markdown")

    user_name = user.first_name or user.username or "Участник"

    fake_message = query.message
    fake_message.from_user = user
    
    await send_role_confirmation_request(fake_message, user_name, role_key, role_name)
    
    await query.answer("✅ Запрос отправлен!", show_alert=False)


async def getroles(message: types.Message) -> None:
    user = message.from_user
    add_user(user.id, user.username, user.first_name, user.last_name)

    reply_markup = await get_roles_markup()

    help_text = (
        "📋 **КАК ВЫБРАТЬ РОЛЬ**\n\n"
        "Нажми на нужную кнопку ниже, чтобы запросить роль у администраторов.\n"
    )

    help_text += (
        "\n✅ Администратор подтвердит твой выбор в группе\n"
        "✅ Роль будет выдана автоматически"
    )

    await message.answer(help_text, reply_markup=reply_markup, parse_mode="Markdown")


async def approve_role_handler(query: types.CallbackQuery) -> None:
    if query.from_user.id not in ADMIN_IDS:
        await query.answer("❌ У вас нет прав администратора", show_alert=True)
        return

    data_parts = query.data.split("_")
    if len(data_parts) < 4:
        await query.answer("❌ Ошибка парсинга данных", show_alert=True)
        return

    user_id = int(data_parts[2])
    role_key = data_parts[3]

    if role_key not in ROLES:
        await query.answer("❌ Неизвестная роль", show_alert=True)
        return

    add_user_role(user_id, role_key)
    role_name = ROLES[role_key]["name"]

    log_action(user_id, "role_approved", role_key)
    log_action(query.from_user.id, "role_approved_by_admin", f"{user_id}_{role_key}")

    success_text = (
        f"✅ **Роль выдана!**\n\n"
        f"👤 Пользователь: <a href='tg://user?id={user_id}'>User {user_id}</a>\n"
        f"🎯 Роль: {role_name}\n"
        f"👨‍💼 Одобрено администратором @{query.from_user.username or query.from_user.first_name}"
    )

    try:
        await query.message.edit_text(
            text=success_text,
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Cannot edit message: {e}")

    await query.answer("✅ Роль выдана!", show_alert=False)

    logger.info(f"Admin {query.from_user.username} approved role {role_name} for user {user_id}")


async def reject_role_handler(query: types.CallbackQuery) -> None:
    if query.from_user.id not in ADMIN_IDS:
        await query.answer("❌ У вас нет прав администратора", show_alert=True)
        return

    # Парс callback_data: reject_role_{user_id}_{role_key}
    data_parts = query.data.split("_")
    if len(data_parts) < 4:
        await query.answer("❌ Ошибка парсинга данных", show_alert=True)
        return

    user_id = int(data_parts[2])
    role_key = data_parts[3]

    if role_key not in ROLES:
        await query.answer("❌ Неизвестная роль", show_alert=True)
        return

    role_name = ROLES[role_key]["name"]

    log_action(query.from_user.id, "role_rejected_by_admin", f"{user_id}_{role_key}")

    reject_text = (
        f"❌ **Запрос отклонен**\n\n"
        f"👤 Пользователь: <a href='tg://user?id={user_id}'>User {user_id}</a>\n"
        f"🎯 Роль: {role_name}\n"
        f"👨‍💼 Отклонено администратором @{query.from_user.username or query.from_user.first_name}"
    )

    try:
        await query.message.edit_text(
            text=reject_text,
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Cannot edit message: {e}")

    await query.answer("❌ Запрос отклонен", show_alert=False)

    logger.info(f"Admin {query.from_user.username} rejected role {role_name} for user {user_id}")


async def stats(message: types.Message) -> None:
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ У тебя нет доступа к этой команде")
        return

    stats_data = get_role_stats()
    total_users = stats_data["total_users"]
    role_counts = stats_data["role_counts"]

    if total_users == 0:
        await message.answer("📊 Пока нет выбранных ролей")
        return

    stats_text = f"📊 **СТАТИСТИКА BUILDSPACE**\n\n👥 Всего участников с ролями: {total_users}\n"
    stats_text += f"👤 Всего участников в группе: {get_user_count()}\n\n"
    stats_text += "**По ролям:**\n"

    for role_key, count in sorted(role_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total_users * 100) if total_users > 0 else 0
        bar_length = int(percentage / 5)
        bar = "█" * bar_length + "░" * (20 - bar_length)
        stats_text += f"{ROLES[role_key]['emoji']} {ROLES[role_key]['name']}: {count} ({percentage:.1f}%)\n   {bar}\n"

    await message.answer(stats_text, parse_mode="Markdown")


async def announce(message: types.Message) -> None:
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ У тебя нет доступа к этой команде")
        return

    if not message.text or len(message.text.split(" ", 1)) < 2:
        await message.answer("📢 Использование: /announce <сообщение>")
        return

    announcement = message.text.split(" ", 1)[1]

    if GROUP_CHAT_ID:
        try:
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=f"📢 **ОБЪЯВЛЕНИЕ**\n\n{announcement}",
                parse_mode="Markdown"
            )
            await message.answer("✅ Объявление отправлено!")
            log_action(message.from_user.id, "announcement_sent", announcement[:100])
        except Exception as e:
            await message.answer(f"❌ Ошибка при отправке: {e}")
    else:
        await message.answer("❌ GROUP_CHAT_ID не настроен")


async def set_roles_message(message: types.Message) -> None:
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ У тебя нет доступа к этой команде")
        return

    if GROUP_CHAT_ID:
        try:
            info_text = (
                "📋 **КАК ВЫБРАТЬ РОЛЬ В BUILDSPACE**\n\n"
                "Чтобы выбрать свою роль, напиши в группу:\n"
                "`Выбираю: Developer`\n\n"
                "Доступные роли:\n"
            )

            for role_key, role_data in ROLES.items():
                info_text += f"  • {role_data['emoji']} {role_data['name']}\n"

            info_text += (
                "\n✅ Администратор подтвердит твой выбор\n"
                "✅ Роль будет выдана автоматически"
            )

            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=info_text,
                parse_mode="Markdown"
            )
            await message.answer("✅ Информация о выборе ролей отправлена в группу!")
            log_action(message.from_user.id, "roles_info_sent", "Admin sent roles info")
        except Exception as e:
            await message.answer(f"❌ Ошибка: {e}")
    else:
        await message.answer("❌ GROUP_CHAT_ID не настроен")


router.message.register(start, Command("start"))
router.message.register(help_command, Command("help"))
router.message.register(getroles, Command("getroles"))
router.message.register(stats, Command("stats"))
router.message.register(announce, Command("announce"))
router.message.register(set_roles_message, Command("set_roles_message"))


router.message.register(handle_group_message)


router.callback_query.register(user_role_request_handler, F.data.startswith("request_role_"))
router.callback_query.register(approve_role_handler, F.data.startswith("approve_role_"))
router.callback_query.register(reject_role_handler, F.data.startswith("reject_role_"))

router.chat_member.register(new_chat_member)

dp.include_router(router)


async def main() -> None:
    logger.info("================================================")
    logger.info("🚀 BuildSpace Community Bot started successfully")
    logger.info(f"📊 Admin IDs: {ADMIN_IDS}")
    logger.info(f"👥 Group Chat ID: {GROUP_CHAT_ID}")
    logger.info("================================================")

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped")
