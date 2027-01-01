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
from app.models import Family, GroceryItem, Market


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


def test_family_is_an_independent_entity():
    assert Family.__tablename__ == "family"
    assert not Family.__table__.foreign_keys
    assert not Family.__mapper__.relationships


def test_family_crud():
    response = client.post("/families/", json={"name": "Smith"})
    assert response.status_code == 201
    created = response.json()
    family_id = created["id"]
    assert created["name"] == "Smith"

    assert client.get("/families/").json() == [created]
    assert client.get(f"/families/{family_id}").json() == created
    assert client.post("/families/", json={"name": "", "extra": "no"}).status_code == 422

    updated = client.put(f"/families/{family_id}", json={"name": "Jones"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Jones"

    assert client.delete(f"/families/{family_id}").status_code == 204
    assert client.get(f"/families/{family_id}").status_code == 404
    assert client.delete(f"/families/{family_id}").status_code == 404


def test_market_is_an_independent_entity():
    assert Market.__tablename__ == "market"
    assert not Market.__table__.foreign_keys
    assert not Market.__mapper__.relationships


def test_market_crud():
    response = client.post("/markets/", json={"name": "Fresh Mart"})
    assert response.status_code == 201
    created = response.json()
    market_id = created["id"]
    assert created["name"] == "Fresh Mart"
    assert created["description"] is None

    assert client.get("/markets/").json() == [created]
    assert client.get(f"/markets/{market_id}").json() == created
    assert client.post("/markets/", json={"name": "", "extra": "no"}).status_code == 422

    updated = client.put(
        f"/markets/{market_id}",
        json={"name": "Corner Market", "description": "Open late on weekends"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Corner Market"
    assert updated.json()["description"] == "Open late on weekends"

    cleared = client.put(f"/markets/{market_id}", json={"description": None})
    assert cleared.status_code == 200
    assert cleared.json()["name"] == "Corner Market"
    assert cleared.json()["description"] is None

    assert client.delete(f"/markets/{market_id}").status_code == 204
    assert client.get(f"/markets/{market_id}").status_code == 404
    assert client.delete(f"/markets/{market_id}").status_code == 404

    with_description = client.post(
        "/markets/",
        json={"name": "Farmers Market", "description": "Saturday mornings"},
    )
    assert with_description.status_code == 201
    assert with_description.json()["description"] == "Saturday mornings"


def test_create_and_read_grocery():
    response = client.post(
        "/groceries/",
        json={"name": "Apple"},
    )
    assert response.status_code == 201
    created = response.json()
    assert created["name"] == "Apple"
    assert created["id"] == 1
    assert "price" not in created
    assert "category" not in created
    assert "quantity" not in created

    response = client.get("/groceries/")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Apple"


def test_update_grocery():
    created = client.post(
        "/groceries/",
        json={"name": "Milk"},
    ).json()

    assert client.put(
        f"/groceries/{created['id']}",
        json={"price": 3.5},
    ).status_code == 422

    for unsupported_field in ({"category": "Dairy"}, {"quantity": 2}):
        assert client.put(
            f"/groceries/{created['id']}",
            json=unsupported_field,
        ).status_code == 422

    response = client.put(f"/groceries/{created['id']}", json={"name": "Oat milk"})
    assert response.status_code == 200
    assert response.json()["name"] == "Oat milk"


def test_delete_grocery_and_missing_item():
    created = client.post(
        "/groceries/",
        json={"name": "Bread"},
    ).json()

    response = client.delete(f"/groceries/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/groceries/{created['id']}").status_code == 404
    assert client.delete(f"/groceries/{created['id']}").status_code == 404


def test_validation_and_filters():
    client.post(
        "/groceries/",
        json={"name": "Rice"},
    )

    assert client.post(
        "/groceries/",
        json={"name": ""},
    ).status_code == 422
    assert client.post(
        "/groceries/",
        json={"name": "Beans", "category": "Pantry"},
    ).status_code == 422
    assert client.post(
        "/groceries/",
        json={"name": "Beans", "quantity": 2},
    ).status_code == 422

    response = client.get("/groceries/", params={"name": "Ri"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_grocery_item_crud_and_parent_validation():
    grocery = client.post("/groceries/", json={"name": "Milk"}).json()
    grocery_id = grocery["id"]

    assert client.post(
        "/groceries/999/items/",
        json={"name": "1 liter of brand A"},
    ).status_code == 404

    response = client.post(
        f"/groceries/{grocery_id}/items/",
        json={"name": "1 liter of brand A"},
    )
    assert response.status_code == 201
    item = response.json()
    item_id = item["id"]
    assert item["name"] == "1 liter of brand A"
    assert item["grocery_id"] == grocery_id

    assert client.get(f"/groceries/{grocery_id}/items/").json() == [item]
    assert client.get(f"/groceries/{grocery_id}/items/{item_id}").json() == item
    assert client.get(f"/groceries/{grocery_id + 1}/items/{item_id}").status_code == 404

    updated = client.put(
        f"/groceries/{grocery_id}/items/{item_id}",
        json={"name": "2 liters of brand B"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "2 liters of brand B"

    assert client.delete(f"/groceries/{grocery_id}/items/{item_id}").status_code == 204
    assert client.delete(f"/groceries/{grocery_id}/items/{item_id}").status_code == 404


def test_deleting_grocery_cascades_to_items():
    grocery = client.post("/groceries/", json={"name": "Milk"}).json()
    grocery_id = grocery["id"]
    assert client.post(
        f"/groceries/{grocery_id}/items/",
        json={"name": "1 liter of brand A"},
    ).status_code == 201

    assert client.delete(f"/groceries/{grocery_id}").status_code == 204

    db = TestingSessionLocal()
    try:
        assert db.query(GroceryItem).filter_by(grocery_id=grocery_id).count() == 0
    finally:
        db.close()
