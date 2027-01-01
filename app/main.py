from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import families, groceries, grocery_items, markets

app = FastAPI(
    title="Grocery API",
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
app.include_router(grocery_items.router)
app.include_router(families.router)
app.include_router(markets.router)


@app.get("/")
def root():
    return {"message": "Welcome to the Grocery API", "docs": "/docs"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
