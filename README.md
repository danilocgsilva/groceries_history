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
│   ├── models/
│   │   ├── __init__.py
│   │   └── grocery.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── grocery_base.py
│   │   ├── grocery_create.py
│   │   ├── grocery_update.py
│   │   └── grocery_response.py
│   ├── crud.py
│   └── routers/
│       ├── __init__.py
│       └── groceries.py
├── requirements.txt
├── .env
├── README.md
├── tests/
│   └── test_api.py
├── .env.example
├── .gitignore
├── index.html
├── package.json
├── package-lock.json
├── public/
│   ├── favicon.svg
│   └── icons.svg
├── src/
│   ├── App.vue
│   ├── main.ts
│   ├── services/
│   │   └── groceries.ts
│   ├── types/
│   │   └── grocery.ts
│   └── style.css
├── tsconfig.app.json
├── tsconfig.json
├── tsconfig.node.json
└── vite.config.ts
```

## 📦 requirements.txt

The backend dependencies, including Alembic and the PostgreSQL driver, are
listed in `requirements.txt`.

## 🗄️ app/database.py

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 🛢️ app/models/grocery.py

```python
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from ..database import Base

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

## 📋 Pydantic schemas

Each schema class is in its own module. `GroceryCreate` and `GroceryResponse`
reuse the shared fields from `GroceryBase`.

### app/schemas/grocery_base.py

```python
from pydantic import BaseModel, Field

class GroceryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=50)
    quantity: int = Field(1, ge=1)
    price: float = Field(0.0, ge=0.0)
```

### app/schemas/grocery_create.py

```python
from .grocery_base import GroceryBase

class GroceryCreate(GroceryBase):
    pass
```

### app/schemas/grocery_update.py

```python
from typing import Optional
from pydantic import BaseModel, Field

class GroceryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    quantity: Optional[int] = Field(None, ge=1)
    price: Optional[float] = Field(None, ge=0.0)
```

### app/schemas/grocery_response.py

```python
from datetime import datetime
from typing import Optional
from .grocery_base import GroceryBase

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
from .schemas.grocery_create import GroceryCreate
from .schemas.grocery_update import GroceryUpdate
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
from ..schemas.grocery_create import GroceryCreate
from ..schemas.grocery_update import GroceryUpdate
from ..schemas.grocery_response import GroceryResponse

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
from .routers import groceries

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

`app/models/__init__.py` imports the model so importing `app.models` registers
it with SQLAlchemy's metadata:

```python
from .grocery import Grocery
```

## 📝 .env

```env
DATABASE_URL=postgresql+psycopg://user:password@host:5432/database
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

# Configure PostgreSQL in .env (see .env.example), then apply migrations
alembic upgrade head

# Run the server
uvicorn app.main:app --reload

# Run tests
pytest
```

`DATABASE_URL` must be a PostgreSQL SQLAlchemy URL, for example
`postgresql+psycopg://user:password@host:5432/database`. The application no
longer creates tables at startup; use `alembic upgrade head` to create or
upgrade the schema. Create future revisions with
`alembic revision --autogenerate -m "description"` and apply them with
`alembic upgrade head`.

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

## 🖥️ Vue.js frontend with TypeScript

The frontend is a Vue 3 single-page application written in TypeScript and
served in development by Vite. Its Material Design interface is built with
Vuetify and Material Design Icons. It uses the API above for grocery data; the
API remains responsible for validation and persistence.

### Prerequisites

Node.js and npm are available in the current environment. Check their versions
before getting started:

```bash
node --version
npm --version
```

### Run the frontend

From the repository root, install the dependencies and create a local
environment file:

```bash
npm install
cp .env.example .env.local
```

The local environment file points the app at the FastAPI server:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Start the frontend development server:

```bash
npm run dev
```

In a second terminal, start the FastAPI server from the backend project
directory:

```bash
uvicorn app.main:app --reload
```

Vite prints the local frontend URL when it starts. To verify the production
bundle, run these commands from the repository root:

```bash
npm run build
npm run preview
```

### Frontend organization and behavior

- `src/types/grocery.ts` defines the TypeScript grocery model and API
  payload types. A grocery response contains `id`, `name`, `category`,
  `quantity`, `price`, `created_at`, and `updated_at`.
- `src/services/groceries.ts` contains typed HTTP functions for
  listing, creating, updating, and deleting groceries. Build request URLs
  from `import.meta.env.VITE_API_BASE_URL`; list requests can use the API's
  `name`, `category`, `skip`, and `limit` query parameters.
- `src/App.vue` presents the grocery list and create/edit form, and
  handles loading, empty, and API error states.

The UI uses `POST /groceries/` to create, `GET /groceries/` to list,
`GET /groceries/{id}` to fetch one, `PUT /groceries/{id}` to update, and
`DELETE /groceries/{id}` to delete. The API returns `404` for missing grocery
IDs.

### Allowing browser requests to the API

The development frontend and API use different local origins, so configure
FastAPI CORS before making browser requests. Add the middleware after creating
the `FastAPI` instance in `app/main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

For deployment, set the allowed origin to the actual frontend origin instead
of allowing every origin.

## 📂 One class per file: tradeoffs

There is no problem with this organization. It is familiar in Java and PHP
projects, makes individual classes easier to find, and can scale well as a
project grows. The tradeoff is more files and imports to navigate; for a small
application, keeping a few closely related schemas together can be simpler.
Choose a consistent layout and avoid circular imports as the application grows.

