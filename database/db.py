import os
import aiosqlite


DB_PATH = "database/poderbot.db"


async def init_db():
    os.makedirs("database", exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as db:

        await db.execute("""
            CREATE TABLE IF NOT EXISTS child_bots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_token_encrypted TEXT NOT NULL UNIQUE,
                bot_username TEXT,
                bot_name TEXT,
                active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                bot_id INTEGER NOT NULL,
                username TEXT,
                role TEXT DEFAULT 'admin',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(telegram_id, bot_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                bot_id INTEGER NOT NULL,
                username TEXT,
                first_name TEXT,
                assigned_admin INTEGER,
                tag TEXT,
                is_blocked INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(telegram_id, bot_id)
            )
        """)

                # Проверяем наличие поля ответственного администратора
        cursor = await db.execute(
            "PRAGMA table_info(users)"
        )

        columns = {
            row[1] for row in await cursor.fetchall()
        }

        if "assigned_admin_id" not in columns:
            await db.execute("""
                ALTER TABLE users
                ADD COLUMN assigned_admin_id INTEGER
            """)
        
        await db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                admin_id INTEGER,
                direction TEXT NOT NULL,
                message_type TEXT,
                telegram_message_id INTEGER,
                message_text TEXT,
                caption TEXT,
                file_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Обновление структуры старой базы данных
        cursor = await db.execute(
            "PRAGMA table_info(messages)"
        )
        columns = {
            row[1] for row in await cursor.fetchall()
        }

        new_columns = {
            "message_text": "TEXT",
            "caption": "TEXT",
            "file_id": "TEXT"
        }

        for column, column_type in new_columns.items():
            if column not in columns:
                await db.execute(
                    f"ALTER TABLE messages ADD COLUMN "
                    f"{column} {column_type}"
                ) 

        await db.execute("""
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_id INTEGER NOT NULL,
                metric TEXT NOT NULL,
                value INTEGER DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(bot_id, metric)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS action_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_id INTEGER,
                admin_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.commit()
