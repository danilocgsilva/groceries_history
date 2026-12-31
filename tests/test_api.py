import os

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# The API's configured engine is not used by these tests; requests use the
# in-memory SQLite engine below.
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://test:test@localhost/test",
)

from app.database import Base, get_db
from app.main import app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_create_and_read_grocery():
    response = client.post(
        "/groceries/",
        json={"name": "Apple", "category": "Fruits", "quantity": 5, "price": 1.5},
    )
    assert response.status_code == 201
    created = response.json()
    assert created["name"] == "Apple"
    assert created["id"] == 1

    response = client.get("/groceries/")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Apple"


def test_update_grocery():
    created = client.post(
        "/groceries/",
        json={"name": "Milk", "category": "Dairy", "quantity": 1, "price": 3.0},
    ).json()

    response = client.put(f"/groceries/{created['id']}", json={"price": 3.5, "quantity": 2})
    assert response.status_code == 200
    assert response.json()["price"] == 3.5
    assert response.json()["quantity"] == 2


def test_delete_grocery_and_missing_item():
    created = client.post(
        "/groceries/",
        json={"name": "Bread", "category": "Bakery", "quantity": 1, "price": 2.0},
    ).json()

    response = client.delete(f"/groceries/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/groceries/{created['id']}").status_code == 404
    assert client.delete(f"/groceries/{created['id']}").status_code == 404


def test_validation_and_filters():
    client.post(
        "/groceries/",
        json={"name": "Rice", "category": "Pantry", "quantity": 1, "price": 4.0},
    )

    assert client.post(
        "/groceries/",
        json={"name": "", "category": "Pantry", "quantity": 1, "price": 4.0},
    ).status_code == 422

    response = client.get("/groceries/", params={"category": "pan"})
    assert response.status_code == 200
    assert len(response.json()) == 1
