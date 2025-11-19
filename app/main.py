# app/main.py
from fastapi import FastAPI
from .database import engine, Base
from .routers import tasks as tasks_router

app = FastAPI(title="Todo API - FastAPI (Windows friendly)")

app.include_router(tasks_router.router)

@app.on_event("startup")
def on_startup():
    # Crea tablas (solo para desarrollo). En producción usa migraciones.
    Base.metadata.create_all(bind=engine)
