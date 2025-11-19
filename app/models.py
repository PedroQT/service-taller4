# app/models.py
from sqlalchemy import Column, String, Boolean, DateTime, Text, Integer
from sqlalchemy.sql import func
import uuid
from .database import Base

def gen_uuid():
    return str(uuid.uuid4())

class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=gen_uuid)
    title = Column(String, nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
    updated_at = Column(DateTime(timezone=False), nullable=False, server_default=func.now())
    deleted = Column(Boolean, nullable=False, default=False)

class QueueOperation(Base):
    __tablename__ = "queue_operations"
    id = Column(String, primary_key=True, default=gen_uuid)
    entity = Column(String, nullable=False)  # 'task'
    entity_id = Column(String, nullable=False)
    op = Column(String, nullable=False)  # CREATE | UPDATE | DELETE
    payload = Column(Text)
    created_at = Column(Integer, nullable=False)
    attempt_count = Column(Integer, nullable=False, default=0)
    last_error = Column(Text)

class IdempotencyKey(Base):
    __tablename__ = "idempotency_keys"
    key = Column(String, primary_key=True)
    created_at = Column(DateTime, server_default=func.now())
    response_status = Column(Integer)
    response_body = Column(Text)
