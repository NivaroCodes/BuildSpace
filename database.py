"""
Database module для BuildSpace Bot
Сохранение информации о пользователях и их ролях
"""

import sqlite3
import logging
from datetime import datetime
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)

DB_FILE = "buildspace_bot.db"


def init_database() -> None:
    """Инициализация базы данных"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # Таблица пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Таблица ролей пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_roles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role_key TEXT NOT NULL,
                selected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                UNIQUE(user_id, role_key)
            )
        """)

        # Таблица логов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        logger.info("Database initialized successfully")
    except sqlite3.Error as e:
        logger.error(f"Database initialization error: {e}")
    finally:
        conn.close()


def add_user(user_id: int, username: Optional[str] = None, first_name: Optional[str] = None,
             last_name: Optional[str] = None) -> None:
    """Добавление или обновление пользователя"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO users (user_id, username, first_name, last_name, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_id, username, first_name, last_name))

        conn.commit()
        logger.info(f"User {user_id} added/updated")
    except sqlite3.Error as e:
        logger.error(f"Error adding user: {e}")
    finally:
        conn.close()


def add_user_role(user_id: int, role_key: str) -> None:
    """Добавление роли пользователю"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR IGNORE INTO user_roles (user_id, role_key)
            VALUES (?, ?)
        """, (user_id, role_key))

        conn.commit()
        logger.info(f"Role '{role_key}' added to user {user_id}")
    except sqlite3.Error as e:
        logger.error(f"Error adding role: {e}")
    finally:
        conn.close()


def remove_user_role(user_id: int, role_key: str) -> None:
    """Удаление роли у пользователя"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM user_roles
            WHERE user_id = ? AND role_key = ?
        """, (user_id, role_key))

        conn.commit()
        logger.info(f"Role '{role_key}' removed from user {user_id}")
    except sqlite3.Error as e:
        logger.error(f"Error removing role: {e}")
    finally:
        conn.close()


def get_user_roles(user_id: int) -> List[str]:
    """Получение всех ролей пользователя"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT role_key FROM user_roles
            WHERE user_id = ?
            ORDER BY selected_at
        """, (user_id,))

        roles = [row[0] for row in cursor.fetchall()]
        conn.close()
        return roles
    except sqlite3.Error as e:
        logger.error(f"Error getting user roles: {e}")
        return []


def has_user_role(user_id: int, role_key: str) -> bool:
    """Проверка наличия роли у пользователя"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 1 FROM user_roles
            WHERE user_id = ? AND role_key = ?
        """, (user_id, role_key))

        result = cursor.fetchone() is not None
        conn.close()
        return result
    except sqlite3.Error as e:
        logger.error(f"Error checking role: {e}")
        return False


def get_role_stats() -> dict:
    """Получение статистики по ролям"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        # Общее количество пользователей
        cursor.execute("SELECT COUNT(DISTINCT user_id) FROM user_roles")
        total_users = cursor.fetchone()[0]

        # Количество пользователей по ролям
        cursor.execute("""
            SELECT role_key, COUNT(user_id) as count
            FROM user_roles
            GROUP BY role_key
            ORDER BY count DESC
        """)

        role_counts = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()

        return {
            "total_users": total_users,
            "role_counts": role_counts
        }
    except sqlite3.Error as e:
        logger.error(f"Error getting stats: {e}")
        return {"total_users": 0, "role_counts": {}}


def log_action(user_id: int, action: str, details: str = "") -> None:
    """Логирование действий пользователя"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO logs (user_id, action, details)
            VALUES (?, ?, ?)
        """, (user_id, action, details))

        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        logger.error(f"Error logging action: {e}")


def get_user_count() -> int:
    """Получение общего количества пользователей"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(DISTINCT user_id) FROM users")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    except sqlite3.Error as e:
        logger.error(f"Error getting user count: {e}")
        return 0
