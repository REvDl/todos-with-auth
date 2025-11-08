import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status, Body
from core import access_token_verify
from database import get_db_connect
from models import UserResponse, UpdateUser
from services import read_user
from services.users import update_user, delete_user

users = APIRouter(prefix='/users', tags=['users'])


@users.get("/", status_code=status.HTTP_200_OK, response_model=UserResponse)
async def read_users(db:asyncpg.Connection = Depends(get_db_connect),
                     token_data:dict = Depends(access_token_verify)):
    user_id = token_data["id"]
    try:
        return await read_user(user_id, db)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@users.put("/", status_code=status.HTTP_200_OK, response_model=UserResponse)
async def update_users(update: UpdateUser = Body(...),
                        db: asyncpg.Connection = Depends(get_db_connect),
                        token_data:dict = Depends(access_token_verify)):

    user_id = token_data["id"]
    try:
        return await update_user(update, user_id, db)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))



@users.delete("/", status_code=status.HTTP_204_NO_CONTENT)
async def delete_users(db:asyncpg.Connection = Depends(get_db_connect),
                       token_data:dict = Depends(access_token_verify)):

    user_id = token_data["id"]
    try:
        await delete_user(user_id, db)
        return
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))




