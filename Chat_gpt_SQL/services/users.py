import asyncpg
from core import hash_password, verify_password
from models import CreateUser, UserResponse, UpdateUser
from services import check_user_uniqueness, check_user_exists


async def create_user(create:CreateUser,
                      db:asyncpg.Connection):
    await check_user_uniqueness(db, create.username)
    result = await db.fetchrow("""
    INSERT INTO users (username, password_hash)
    VALUES ($1, $2)
    RETURNING id, username;
    """,
create.username,
        hash_password(create.password))
    return UserResponse(**dict(result))


async def read_user(id:int, db:asyncpg.Connection):
    result = await db.fetchrow("""
    SELECT id, username
    FROM users
    WHERE id = $1;
    """, id)

    if result is None:
        raise ValueError(f"User with ID {id} not found.")
    return UserResponse(**dict(result))


async def delete_user(id:int, db:asyncpg.Connection):
    await check_user_exists(db, id)
    command_tag = await db.execute("""
        DELETE FROM users
        WHERE id = $1;
        """, id)
    if command_tag.endswith(" 0"):
        raise ValueError(f"User with {id} not found")
    return


async def update_user(update:UpdateUser,
                      id:int, db:asyncpg.Connection):
    await check_user_exists(db, id)
    password_hash = hash_password(update.password) if update.password and update.password.strip() else None
    result = await db.fetchrow("""
    UPDATE users
    SET username = COALESCE($1, username),
    password_hash = COALESCE($2, password_hash)
    WHERE id = $3
    RETURNING id, username;
    """,
    update.username,
    password_hash,
    id)
    if result is None:
        raise ValueError(f"User with ID {id} not found.")
    return UserResponse(**dict(result))




async def authenticate_user(db:asyncpg.Connection, username:str, password:str) -> UserResponse | None:
    result = await db.fetchrow("SELECT * FROM users WHERE username = $1", username)
    if not result:
        return None
    if not verify_password(password, result["password_hash"]):
        return None
    return UserResponse(**dict(result))


