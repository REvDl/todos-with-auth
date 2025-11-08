import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status, Query
from core import access_token_verify
from database import get_db_connect
from models import TodoResponse, CreateTodo, UpdateTodo, TodoPagination, TodoFilters
from services import create_todo, read_todo, update_todo, delete_todo, parse_sort, read_all_todos, update_todos, analytics, validation_timezone

todos = APIRouter(prefix='/todos', tags=['todos'])


@todos.get("/analytics", status_code=status.HTTP_200_OK, summary="Аналитика задач пользователя")
async def analytics_route(timezone:str,
                          db:asyncpg.Connection = Depends(get_db_connect),
                          token_data:dict = Depends(access_token_verify)):
    user_id = token_data["id"]
    try:
        valid_time = validation_timezone(timezone)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    result = await analytics(user_id, valid_time, db)
    return result


@todos.post("/", status_code=status.HTTP_201_CREATED, response_model=TodoResponse)
async def create_new_todo(todo:CreateTodo,
                          db:asyncpg.Connection=Depends(get_db_connect),
                          token_data:dict = Depends(access_token_verify)
                          ):
    user_id = token_data["id"]
    try:
        return await create_todo(todo, user_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@todos.get("/{id}", status_code=status.HTTP_200_OK, response_model=TodoResponse)
async def read_new_todo(id:int,
                        db:asyncpg.Connection = Depends(get_db_connect),
                        token_data:dict = Depends(access_token_verify)):
    user_id = token_data["id"]
    try:
        return await read_todo(id, user_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@todos.get("/", status_code=status.HTTP_200_OK, response_model=list[TodoResponse])
async def read_all_todo(pag:TodoPagination = Depends(),
                         filters:TodoFilters = Depends(),
                         db:asyncpg.Connection = Depends(get_db_connect),
                         token = Depends(access_token_verify)
                         ):
    user_id = token["id"]
    try:
        field, order = parse_sort(pag.sort_by)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    result = await read_all_todos(user_id, pag, filters, db, field, order)
    return [TodoResponse(**dict(row)) for row in result]



@todos.put("/{id}", status_code=status.HTTP_200_OK, response_model=TodoResponse)
async def update_new_todo(id:int,
                          update:UpdateTodo,
                          db:asyncpg.Connection = Depends(get_db_connect),
                          token_data:dict = Depends(access_token_verify)):
    user_id = token_data["id"]
    try:
        return await update_todo(id, update, user_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@todos.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_new_todo(id:int,
                          db:asyncpg.Connection = Depends(get_db_connect),
                          token_data:dict = Depends(access_token_verify)):
    user_id = token_data["id"]
    try:
        await delete_todo(id, user_id, db)
        return
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@todos.patch("/", status_code=status.HTTP_200_OK, summary="Обновление всех задач")
async def update_all_todos(idl: list[int] = Query(..., min_length=1),
                           completed: bool= Query(...),
                           db:asyncpg.Connection = Depends(get_db_connect),
                           token_data:dict = Depends(access_token_verify)):
    user_id = token_data["id"]
    result = await update_todos(completed, idl, user_id, db)
    return result

