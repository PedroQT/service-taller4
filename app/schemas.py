# app/schemas.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TaskBase(BaseModel):
    title: str
    completed: bool = False

class TaskCreate(TaskBase):
    id: Optional[str] = None
    updatedAt: Optional[datetime] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    completed: Optional[bool] = None
    updatedAt: datetime

class TaskOut(BaseModel):
    id: str
    title: str
    completed: bool
    updatedAt: datetime

    class Config:
        orm_mode = True
        fields = {'updatedAt': 'updated_at'}
