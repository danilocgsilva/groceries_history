from sqlalchemy.orm import Session

from .models import Grocery
from .schemas.grocery_create import GroceryCreate
from .schemas.grocery_update import GroceryUpdate


def get_grocery(db: Session, grocery_id: int) -> Grocery | None:
    return db.query(Grocery).filter(Grocery.id == grocery_id).first()


def get_groceries(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category: str | None = None,
    name: str | None = None,
) -> list[Grocery]:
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


def update_grocery(
    db: Session,
    grocery_id: int,
    grocery: GroceryUpdate,
) -> Grocery | None:
    db_grocery = get_grocery(db, grocery_id)
    if db_grocery is None:
        return None

    for field, value in grocery.model_dump(exclude_unset=True).items():
        setattr(db_grocery, field, value)

    db.commit()
    db.refresh(db_grocery)
    return db_grocery


def delete_grocery(db: Session, grocery_id: int) -> bool:
    db_grocery = get_grocery(db, grocery_id)
    if db_grocery is None:
        return False
    db.delete(db_grocery)
    db.commit()
    return True
