# app/routers/tasks.py
from fastapi import APIRouter, Depends, HTTPException, Header, Response, status
from typing import Optional, List
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas, models
import json

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("", response_model=List[schemas.TaskOut])
def list_tasks(db: Session = Depends(get_db)):
    tasks = crud.get_tasks(db)
    out = []
    for t in tasks:
        out.append(schemas.TaskOut(
            id=t.id, title=t.title, completed=t.completed, updatedAt=t.updated_at
        ))
    return out

@router.post("", response_model=schemas.TaskOut, status_code=201)
def create_task(payload: schemas.TaskCreate, response: Response,
                idempotency_key: Optional[str] = Header(None),
                db: Session = Depends(get_db)):
    # Idempotency: if key used, return 409 or stored response (simple approach)
    if idempotency_key:
        existing = db.query(models.IdempotencyKey).filter(models.IdempotencyKey.key == idempotency_key).first()
        if existing:
            # Simple: client already used key -> return conflict
            raise HTTPException(status_code=409, detail="Duplicate request (idempotency key used)")
    task = crud.create_task(db, payload)
    if idempotency_key:
        body = {"id": task.id, "title": task.title, "completed": task.completed, "updatedAt": task.updated_at.isoformat()}
        ik = models.IdempotencyKey(key=idempotency_key, response_status=201, response_body=json.dumps(body))
        db.add(ik)
        db.commit()
    return schemas.TaskOut(id=task.id, title=task.title, completed=task.completed, updatedAt=task.updated_at)

@router.get("/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: str, db: Session = Depends(get_db)):
    task = crud.get_task(db, task_id)
    if not task or task.deleted:
        raise HTTPException(status_code=404, detail="Task not found")
    return schemas.TaskOut(id=task.id, title=task.title, completed=task.completed, updatedAt=task.updated_at)

@router.put("/{task_id}", response_model=schemas.TaskOut)
def put_task(task_id: str, payload: schemas.TaskUpdate, db: Session = Depends(get_db)):
    res = crud.update_task(db, task_id, payload)
    if res is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if isinstance(res, dict) and res.get("conflict"):
        # Conflict due to LWW
        current = res["current"]
        raise HTTPException(status_code=409, detail=f"Conflict: server has newer version (updatedAt={current.updated_at.isoformat()})")
    return schemas.TaskOut(id=res.id, title=res.title, completed=res.completed, updatedAt=res.updated_at)

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: str, db: Session = Depends(get_db)):
    res = crud.delete_task(db, task_id, soft=True)
    if res is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)
