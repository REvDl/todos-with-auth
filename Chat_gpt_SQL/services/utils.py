from typing import Any
import asyncpg
import pytz

from models import ALLOWED_SORT_FIELDS, TodoFilters


async def check_user_exists(db:asyncpg.Connection, id:int):
    user_exists = await db.fetchval("""
    SELECT EXISTS(
        SELECT 1 FROM users WHERE id = $1);
        """, id)
    if not user_exists:
        raise ValueError(f"User with ID {id} not found.")

async def check_user_uniqueness(db:asyncpg.Connection, username:str):
    user_exists = await db.fetchval("""
    SELECT EXISTS(
        SELECT 1 FROM users WHERE username = $1);
        """, username)
    if user_exists:
        raise ValueError(f"Conflict: The username '{username}' is already taken")



def parse_sort(sort_by: str):
    if sort_by.startswith("-"):
        field = sort_by[1:]
        order = "DESC"
    else:
        field = sort_by
        order = "ASC"
    if field not in ALLOWED_SORT_FIELDS:
        raise ValueError(f"Invalid sorted:  {field}")
    return field, order


async def read_all_todos(user_id:int,pag, filters: TodoFilters, db, field, order):
    where_clauses = ["user_id = $1"]
    params:list[Any] = [user_id]
    idx = 2

    if filters.completed is not None:
        where_clauses.append(f"completed = ${idx}")
        params.append(filters.completed)
        idx += 1

    if filters.title_contains:
        where_clauses.append(f"title ILIKE ${idx}")
        params.append(f"%{filters.title_contains}%")
        idx += 1

    if filters.created_after:
        where_clauses.append(f"created_at >= ${idx}")
        params.append(filters.created_after)
        idx += 1
    if filters.created_before:
        where_clauses.append(f"created_at <= ${idx}")
        params.append(filters.created_before)
        idx += 1

    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

    query = f"""
        SELECT id, title, description, completed, user_id, created_at, completed_at
        FROM todos
        WHERE {where_sql}
        ORDER BY {field} {order}
        LIMIT ${idx} OFFSET ${idx + 1}
    """
    params.extend([pag.limit, pag.offset])

    rows = await db.fetch(query, *params)
    return [dict(r) for r in rows]

def validation_timezone(timezone:str):
    if timezone not in pytz.all_timezones:
        raise ValueError(f"Invalid timezone: {timezone}")
    return timezone