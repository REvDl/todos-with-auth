from fastapi import FastAPI
from api import auth, todos, users
app = FastAPI()

app.include_router(auth)
app.include_router(todos)
app.include_router(users)