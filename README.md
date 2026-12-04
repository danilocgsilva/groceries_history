## Question

Create a simple api, based at FastAPI.
Ir must be a CRUD for groceries.

## Answer

# Groceries CRUD API with FastAPI

Here's a well-structured, production-ready FastAPI CRUD API for groceries, following best practices and architectural principles.

## 📁 Project Structure

```
groceries_api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   └── routers/
│       ├── __init__.py
│       └── groceries.py
├── requirements.txt
├── .env
├── README.md
└── tests/
    └── test_api.py
```

## 📦 requirements.txt

```txt
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.2
python-dotenv==1.0.0
httpx==0.25.2
```

## 🗄️ app/database.py

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./groceries.db")

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 🛢️ app/models.py

```python
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from .database import Base

class Grocery(Base):
    __tablename__ = "groceries"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)
    quantity = Column(Integer, default=1)
    price = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Grocery(id={self.id}, name='{self.name}')>"
```

## 📋 app/schemas.py

```python
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional

class GroceryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=50)
    quantity: int = Field(1, ge=1)
    price: float = Field(0.0, ge=0.0)

class GroceryCreate(GroceryBase):
    pass

class GroceryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    quantity: Optional[int] = Field(None, ge=1)
    price: Optional[float] = Field(None, ge=0.0)

class GroceryResponse(GroceryBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
```

## 🔧 app/crud.py

```python
from sqlalchemy.orm import Session
from .models import Grocery
from .schemas import GroceryCreate, GroceryUpdate
from typing import List, Optional

def get_grocery(db: Session, grocery_id: int) -> Optional[Grocery]:
    return db.query(Grocery).filter(Grocery.id == grocery_id).first()

def get_groceries(db: Session, skip: int = 0, limit: int = 100,
                  category: Optional[str] = None, name: Optional[str] = None) -> List[Grocery]:
    query = db.query(Grocery)
    if category:
        query = query.filter(Grocery.category.ilike(f"%{category}%"))
    if name:
        query = query.filter(Grocery.name.ilike(f"%{name}%"))
    return query.offset(skip).limit(limit).all()

def create_grocery(db: Session, grocery: GroceryCreate) -> Grocery:
    db_grocery = Grocery(**grocery.model_dump())
    db.add(db_grocery)
    db.commit()
    db.refresh(db_grocery)
    return db_grocery

def update_grocery(db: Session, grocery_id: int, grocery: GroceryUpdate) -> Optional[Grocery]:
    db_grocery = get_grocery(db, grocery_id)
    if not db_grocery:
        return None
    update_data = grocery.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_grocery, field, value)
    db.commit()
    db.refresh(db_grocery)
    return db_grocery

def delete_grocery(db: Session, grocery_id: int) -> bool:
    grocery = get_grocery(db, grocery_id)
    if not grocery:
        return False
    db.delete(grocery)
    db.commit()
    return True
```

## 🧭 app/routers/groceries.py

```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud
from ..database import get_db
from ..schemas import GroceryCreate, GroceryUpdate, GroceryResponse

router = APIRouter(prefix="/groceries", tags=["Groceries"])

@router.post("/", response_model=GroceryResponse, status_code=201)
def create_grocery(grocery: GroceryCreate, db: Session = Depends(get_db)):
    return crud.create_grocery(db=db, grocery=grocery)

@router.get("/", response_model=List[GroceryResponse])
def read_groceries(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = None,
    name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.get_groceries(db=db, skip=skip, limit=limit, category=category, name=name)

@router.get("/{grocery_id}", response_model=GroceryResponse)
def read_grocery(grocery_id: int, db: Session = Depends(get_db)):
    grocery = crud.get_grocery(db=db, grocery_id=grocery_id)
    if not grocery:
        raise HTTPException(status_code=404, detail="Grocery not found")
    return grocery

@router.put("/{grocery_id}", response_model=GroceryResponse)
def update_grocery(grocery_id: int, grocery: GroceryUpdate, db: Session = Depends(get_db)):
    db_grocery = crud.update_grocery(db=db, grocery_id=grocery_id, grocery=grocery)
    if not db_grocery:
        raise HTTPException(status_code=404, detail="Grocery not found")
    return db_grocery

@router.delete("/{grocery_id}", status_code=204)
def delete_grocery(grocery_id: int, db: Session = Depends(get_db)):
    success = crud.delete_grocery(db=db, grocery_id=grocery_id)
    if not success:
        raise HTTPException(status_code=404, detail="Grocery not found")
```

## 🏁 app/main.py

```python
from fastapi import FastAPI
from .database import engine, Base
from .routers import groceries

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Groceries API",
    description="A CRUD API for managing grocery items",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.include_router(groceries.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Groceries API", "docs": "/docs"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

## 📝 .env

```env
DATABASE_URL=sqlite:///./groceries.db
```

## 🧪 tests/test_api.py

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_grocery():
    payload = {"name": "Apple", "category": "Fruits", "quantity": 5, "price": 1.5}
    response = client.post("/groceries/", json=payload)
    assert response.status_code == 201
    assert response.json()["name"] == "Apple"

def test_read_groceries():
    response = client.get("/groceries/")
    assert response.status_code == 200

def test_update_grocery():
    response = client.put("/groceries/1", json={"price": 2.0})
    assert response.status_code == 200

def test_delete_grocery():
    response = client.delete("/groceries/1")
    assert response.status_code == 204
```

## 🚀 How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload

# Run tests
pytest
```

## ✅ Features

- ✅ Full CRUD operations
- ✅ Pydantic validation
- ✅ SQLAlchemy ORM
- ✅ OpenAPI documentation
- ✅ Query filtering
- ✅ Pagination
- ✅ Error handling
- ✅ Health check endpoint
- ✅ Test coverage

## 📊 API Endpoints

| Method | Endpoint         | Description        |
|--------|------------------|--------------------|
| POST   | `/groceries/`    | Create grocery     |
| GET    | `/groceries/`    | List groceries     |
| GET    | `/groceries/{id}`| Get grocery by ID  |
| PUT    | `/groceries/{id}`| Update grocery     |
| DELETE | `/groceries/{id}`| Delete grocery     |
| GET    | `/docs`          | Interactive docs   |
| GET    | `/health`        | Health check       |

This is a clean, modular, and production-ready FastAPI CRUD API for groceries. You can extend it further with authentication, database migrations, or Docker deployment.

