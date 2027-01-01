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
│   │   ├── grocery.py
│   │   └── grocery_item.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── grocery_base.py
│   │   ├── grocery_create.py
│   │   ├── grocery_update.py
│   │   └── grocery_response.py
│   │   ├── grocery_item_base.py
│   │   ├── grocery_item_create.py
│   │   ├── grocery_item_update.py
│   │   └── grocery_item_response.py
│   ├── crud.py
│   └── routers/
│       ├── __init__.py
│       ├── groceries.py
│       └── grocery_items.py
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
│   ├── components/
│   │   └── GroceryEditPage.vue
│   ├── main.ts
│   ├── services/
│   │   └── groceries.ts
│   ├── types/
│   │   └── grocery.ts
│   ├── stores/
│   │   └── navigation.ts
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
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from ..database import Base

class Grocery(Base):
    __tablename__ = "grocery"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Grocery(id={self.id}, name='{self.name}')>"
```

Each grocery can have multiple `GroceryItem` records in the `grocery_item`
table. Every item has a required `grocery_id` foreign key and a name, such as
`1 liter of brand A`. Deleting a grocery also deletes its related items.

The independent `Family` entity is stored in the `family` table with a required
name and creation/update timestamps. It has no relationships to other entities
yet. Apply migration `0005_add_family` to create the table.

The independent `Market` entity is stored in the `market` table with a required
name, an optional description, and creation/update timestamps. It has no
relationships to other entities yet. Apply migrations `0006_add_market` and
`0007_add_market_description` to create and update the table.

## 📋 Pydantic schemas

Each schema class is in its own module. `GroceryCreate` and `GroceryResponse`
reuse the shared fields from `GroceryBase`.

### app/schemas/grocery_base.py

```python
from pydantic import BaseModel, ConfigDict, Field

class GroceryBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=100)
```

### app/schemas/grocery_create.py

```python
from .grocery_base import GroceryBase

class GroceryCreate(GroceryBase):
    pass
```

### app/schemas/grocery_update.py

```python
from pydantic import BaseModel, ConfigDict, Field

class GroceryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(None, min_length=1, max_length=100)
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
                  name: Optional[str] = None) -> List[Grocery]:
    query = db.query(Grocery)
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
    name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.get_groceries(db=db, skip=skip, limit=limit, name=name)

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
    title="Grocery API",
    description="A CRUD API for managing grocery items",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.include_router(groceries.router)

@app.get("/")
def root():
    return {"message": "Welcome to the Grocery API", "docs": "/docs"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

`app/models/__init__.py` imports the model so importing `app.models` registers
the entities with SQLAlchemy's metadata:

```python
from .family import Family
from .grocery import Grocery
from .grocery_item import GroceryItem
from .market import Market
```

## 📝 .env

```env
DATABASE_URL=postgresql+psycopg://user:password@host:5432/groceries
```

## 🧪 tests/test_api.py

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_grocery():
    payload = {"name": "Apple"}
    response = client.post("/groceries/", json=payload)
    assert response.status_code == 201
    assert response.json()["name"] == "Apple"

def test_read_groceries():
    response = client.get("/groceries/")
    assert response.status_code == 200

def test_update_grocery():
    response = client.put("/groceries/1", json={"name": "Green Apple"})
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
| POST   | `/families/`     | Create family      |
| GET    | `/families/`     | List families      |
| GET    | `/families/{id}` | Get family by ID   |
| PUT    | `/families/{id}` | Update family      |
| DELETE | `/families/{id}` | Delete family      |
| POST   | `/markets/`      | Create market      |
| GET    | `/markets/`      | List markets       |
| GET    | `/markets/{id}`  | Get market by ID   |
| PUT    | `/markets/{id}`  | Update market      |
| DELETE | `/markets/{id}`  | Delete market      |
| GET    | `/groceries/{id}/items/` | List its grocery items |
| POST   | `/groceries/{id}/items/` | Add a grocery item |
| GET    | `/groceries/{id}/items/{item_id}` | Get an item |
| PUT    | `/groceries/{id}/items/{item_id}` | Update an item |
| DELETE | `/groceries/{id}/items/{item_id}` | Delete an item |
| GET    | `/docs`          | Interactive docs   |
| GET    | `/health`        | Health check       |

This is a clean, modular FastAPI CRUD API for groceries and families. You can
extend it further with authentication or Docker deployment.

## 🖥️ Vue.js frontend with TypeScript

The frontend is a Vue 3 single-page application written in TypeScript and
served in development by Vite. Its Material Design interface is built with
Vuetify and Material Design Icons. It uses the API above for grocery and family
data; the API remains responsible for validation and persistence.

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

- `src/types/grocery.ts`, `src/types/family.ts`, and `src/types/market.ts`
  define the entity models and API payload types. Grocery items have a required
  `grocery_id` relationship; Family and Market are currently independent.
- `src/services/groceries.ts`, `src/services/families.ts`, and
  `src/services/markets.ts` contain typed CRUD functions. `src/services/api.ts`
  builds request URLs from `import.meta.env.VITE_API_BASE_URL` and reports API
  errors.
- `src/App.vue` provides the shared app bar, theme toggle, and routed page
  outlet. `src/components/GroceriesPage.vue` is the grocery list;
  `src/components/GroceryEditPage.vue` edits a grocery and its related items.
  `src/components/FamiliesPage.vue` and `src/components/FamilyEditPage.vue`
  provide Family CRUD. `src/components/MarketsPage.vue` and
  `src/components/MarketEditPage.vue` provide Market CRUD.
- Vue Router serves groceries at `/groceries` and `/groceries/{grocery_id}`,
  families at `/families` and `/families/{family_id}`, and markets at `/markets`
  and `/markets/{market_id}`. The navigation menu links between the sections
  and provides a back action.
- The header button switches between light and dark themes and remembers the
  selected theme.

The UI uses `POST /groceries/` to create, `GET /groceries/` to list,
`GET /groceries/{id}` to fetch one, `PUT /groceries/{id}` to update, and
`DELETE /groceries/{id}` to delete. The API returns `404` for missing grocery
IDs. Grocery items are nested under their parent grocery, so they cannot be
created or managed without a valid grocery ID.

Family CRUD uses `POST /families/`, `GET /families/`,
`GET /families/{id}`, `PUT /families/{id}`, and `DELETE /families/{id}`.

When deploying the frontend with HTML5 history routing, configure the web
server to serve `index.html` for unknown frontend paths such as
`/groceries/123`.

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

