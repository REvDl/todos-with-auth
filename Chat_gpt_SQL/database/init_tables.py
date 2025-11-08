import asyncio
import asyncpg
from config import settings


async def create_users_table(conn):
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );
    """)
    print("Таблица users создана")


async def create_todos_table(conn):
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id SERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            completed BOOLEAN DEFAULT FALSE,
            user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
            created_at TIMESTAMP DEFAULT NOW(),
            completed_at TIMESTAMP
        );
    """)
    print(" Таблица todos создана")


async def run_table():
    print("Подключаемся к базе")
    conn = await asyncpg.connect(settings.DATABASE_URL)
    print("Соединение установлено")

    try:
        await create_users_table(conn)
        await create_todos_table(conn)
        print("Все таблицы созданы")
    except Exception as e:
        print(f"Ошибка: {type(e).__name__} — {e}")
    finally:
        await conn.close()
        print("Соединение закрыто")


if __name__ == "__main__":
    asyncio.run(run_table())