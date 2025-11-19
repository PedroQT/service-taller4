# app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas
from datetime import datetime
from sqlalchemy import select
import json

def get_tasks(db: Session, include_deleted: bool = False):
    q = db.query(models.Task)
    if not include_deleted:
        q = q.filter(models.Task.deleted == False)
    return q.all()

def get_task(db: Session, task_id: str):
    return db.query(models.Task).filter(models.Task.id == task_id).first()

def create_task(db: Session, task_in: schemas.TaskCreate):
    updated_at = task_in.updatedAt or datetime.utcnow()
    task = models.Task(
        id = task_in.id,
        title = task_in.title,
        completed = task_in.completed,
        updated_at = updated_at,
        deleted = False
    )
    db.add(task)
    try:
        db.commit()
    except Exception:
        db.rollback()
        # if id duplicate, return existing
        return get_task(db, task.id)
    db.refresh(task)
    return task

def update_task(db: Session, task_id: str, task_in: schemas.TaskUpdate):
    task = get_task(db, task_id)
    if not task:
        return None
    incoming_ts = task_in.updatedAt or datetime.utcnow()
    # Last Write Wins: only accept update if incoming >= current
    if incoming_ts < task.updated_at:
        return {"conflict": True, "current": task}
    if task_in.title is not None:
        task.title = task_in.title
    if task_in.completed is not None:
        task.completed = task_in.completed
    task.updated_at = incoming_ts
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

def delete_task(db: Session, task_id: str, soft: bool = True):
    task = get_task(db, task_id)
    if not task:
        return None
    if soft:
        task.deleted = True
        task.updated_at = datetime.utcnow()
        db.add(task)
    else:
        db.delete(task)
    db.commit()
    return task
