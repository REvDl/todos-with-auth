from typing import Any
import asyncpg

from models import CreateTodo, TodoResponse, UpdateTodo, TodoPagination, TodoFilters
from services import check_user_exists, parse_sort


async def create_todo(create:CreateTodo,user_id:int, db: asyncpg.Connection):
    await check_user_exists(db, user_id)
    result = await db.fetchrow("""
    INSERT INTO todos (title, description, user_id)
    VALUES ($1, $2, $3)
    RETURNING id, title, description, completed, user_id, created_at, completed_at
    """,
    create.title,
    create.description,
    user_id
    )
    return TodoResponse(**dict(result))



async def read_todo(id:int, user_id:int, db:asyncpg.Connection):
    await check_user_exists(db, user_id)
    result = await db.fetchrow("""
        SELECT id, title, description, completed, user_id, created_at, completed_at
        FROM todos
        WHERE id = $1 and user_id = $2;
        """,
        id,
        user_id
                               )
    if result is None:
        raise ValueError(f"The task with id {id} was not found or does not belong to the user.")
    return TodoResponse(**dict(result))




async def update_todo(id:int, update:UpdateTodo, user_id:int, db:asyncpg.Connection):
    await check_user_exists(db, user_id)
    result = await db.fetchrow("""
    UPDATE todos
    SET title = COALESCE($1, title),
    description = COALESCE($2, description),
    completed = COALESCE($3, completed),
    completed_at = CASE
        WHEN $3 = true AND completed = false THEN NOW()
        WHEN $3 = false THEN NULL
        ELSE completed_at
    END
    WHERE id = $4 AND user_id = $5
    RETURNING id, title, description, completed, user_id, created_at, completed_at;
    """,
update.title,
    update.description,
    update.completed,
    id,
    user_id
    )
    if result is None:
        raise ValueError(f"The task with id {id} was not found or does not belong to the user {user_id}.")
    return TodoResponse(**dict(result))



async def delete_todo(id:int,user_id:int, db:asyncpg.Connection):
    await check_user_exists(db, user_id)
    result = await db.fetchrow("""
    DELETE FROM todos
    WHERE id = $1 AND user_id = $2
    RETURNING id, title, description, completed, user_id, created_at, completed_at;
    """,
    id,
            user_id)
    if result is None:
        raise ValueError(f"The task with id {id} was not found or does not belong to the user")
    return TodoResponse(**dict(result))



async def pagination_todo(pag:TodoPagination,
                          user_id:int,
                          db:asyncpg.Connection):
    field, order = parse_sort(pag.sort_by)
    result = await db.fetch(f"""
    SELECT * FROM todos
    WHERE user_id = $1
    ORDER BY {field} {order}
    LIMIT $2 OFFSET $3
    """,
    user_id,
    pag.limit,
    pag.offset)
    return [TodoResponse(**dict(row)) for row in result]


async def update_todos(completed:bool, id:list[int], user_id:int, db:asyncpg.Connection):

    result = await db.fetch("""
        UPDATE todos
        SET completed = $1,
        completed_at = CASE
            WHEN $1 = true AND completed = false THEN NOW()
            WHEN $1 = false THEN NULL
            ELSE completed_at
        END
        WHERE id = ANY($2) and user_id = $3
        RETURNING id;
        """,
        completed,
            id,
        user_id)
    update_count = len(result)
    return {"update todo": update_count}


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


async def get_total_count(user_id:int, db:asyncpg.Connection):
    return await db.fetchval("SELECT COUNT(*) FROM todos WHERE user_id = $1", user_id)


async def get_status(user_id:int, db:asyncpg.Connection, ) -> dict:
    row = await db.fetchrow("""
    SELECT
        COUNT(*) FILTER (WHERE completed = true) as true,
        COUNT(*) FILTER (WHERE completed = false) as false
    FROM todos WHERE user_id = $1""", user_id)
    return dict(row)


async def get_average_time(user_id:int, db:asyncpg.Connection) -> int:
    average = await db.fetchval("""
    SELECT AVG(EXTRACT(EPOCH FROM (completed_at - created_at))) / 3600
    FROM todos
    WHERE user_id = $1 AND completed = true""", user_id)
    return average if average else 0



async def get_week_sorted(user_id:int, timezone:str, db:asyncpg.Connection) -> list[dict]:
    sorted_week = await db.fetch("""
    SELECT TRIM(TO_CHAR(created_at AT TIME ZONE $2, 'Day')) AS day_name, COUNT(*) AS task_count
    FROM todos
    WHERE user_id = $1
    GROUP BY day_name, EXTRACT(DOW FROM created_at)
    ORDER BY EXTRACT(DOW FROM created_at)""", user_id, timezone)
    return sorted_week


async def analytics(user_id: int, timezone:str, db: asyncpg.Connection) -> dict:
    total_count = await get_total_count(user_id, db)
    status_count = await get_status(user_id, db)
    average_time = await get_average_time(user_id, db)
    sorted_week = await get_week_sorted(user_id, timezone, db)

    return {"total":total_count,
            "completed_stats":status_count,
            "avg_completion_time_hours":average_time,
            "weekday_distribution":sorted_week}
