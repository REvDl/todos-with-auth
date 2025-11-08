from typing import Optional

from pydantic import BaseModel


class CreateUser(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str

class UpdateUser(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None