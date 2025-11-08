import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from services import authenticate_user, create_user
from core import create_access_token
from database import get_db_connect
from models import CreateUser, UserResponse

auth = APIRouter(prefix="/auth",tags=['auth'])


@auth.post("/login", status_code=status.HTTP_200_OK)
async def login(form_data:OAuth2PasswordRequestForm = Depends(),
                   db:asyncpg.Connection = Depends(get_db_connect)):
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='invalid username or password')
    access_token = create_access_token({"sub": user.username, "id": user.id})
    return {"access_token":access_token, "token_type":"Bearer"}


@auth.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
async def register(user:CreateUser,
                   db:asyncpg.Connection = Depends(get_db_connect)):
    try:
        user = await create_user(user, db)
        return user
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))