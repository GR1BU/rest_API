# app/main.py
from fastapi import FastAPI
from .database import engine, Base
from .routers import router as contacts_router

# створюємо таблиці (для навчального проєкту). У продакшні — використовуйте Alembic.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Contacts API", version="1.0.0")

app.include_router(contacts_router)


@app.get("/api/healthchecker")
def health():
    return {"message": "Welcome to FastAPI Contacts API"}
