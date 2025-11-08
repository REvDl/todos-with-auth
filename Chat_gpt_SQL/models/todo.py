from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime, date


class CreateTodo(BaseModel):
    title: str
    description: str

class TodoResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    user_id: int
    created_at: datetime
    completed_at:Optional[datetime] = None

class UpdateTodo(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

ALLOWED_SORT_FIELDS = {"id", "title", "created_at", "completed", "user_id", "completed_at"}

class TodoPagination(BaseModel):
    limit: int = Field(default=10, ge=1, le=100)
    offset:int = Field(default=0, ge=0)
    sort_by: Optional[str] = "-created_at"


class TodoFilters(BaseModel):
    completed:Optional[bool] = None
    created_after:Optional[date] = None
    created_before:Optional[date] = None
    title_contains:Optional[str] = None

