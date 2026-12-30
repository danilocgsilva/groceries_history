from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .models import Grocery
from .routers import groceries

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Groceries API",
    description="A CRUD API for managing grocery items",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(groceries.router)


@app.get("/")
def root():
    return {"message": "Welcome to the Groceries API", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
