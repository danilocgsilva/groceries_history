from sqlalchemy.orm import Session

from .models import Family, Grocery, GroceryItem, Market
from .schemas.family_create import FamilyCreate
from .schemas.family_update import FamilyUpdate
from .schemas.grocery_create import GroceryCreate
from .schemas.grocery_item_create import GroceryItemCreate
from .schemas.grocery_item_update import GroceryItemUpdate
from .schemas.grocery_update import GroceryUpdate
from .schemas.market_create import MarketCreate
from .schemas.market_update import MarketUpdate


def get_family(db: Session, family_id: int) -> Family | None:
    return db.query(Family).filter(Family.id == family_id).first()


def get_families(db: Session) -> list[Family]:
    return db.query(Family).order_by(Family.id).all()


def create_family(db: Session, family: FamilyCreate) -> Family:
    db_family = Family(**family.model_dump())
    db.add(db_family)
    db.commit()
    db.refresh(db_family)
    return db_family


def update_family(
    db: Session,
    family_id: int,
    family: FamilyUpdate,
) -> Family | None:
    db_family = get_family(db, family_id)
    if db_family is None:
        return None

    for field, value in family.model_dump(exclude_unset=True).items():
        setattr(db_family, field, value)

    db.commit()
    db.refresh(db_family)
    return db_family


def delete_family(db: Session, family_id: int) -> bool:
    db_family = get_family(db, family_id)
    if db_family is None:
        return False
    db.delete(db_family)
    db.commit()
    return True


def get_market(db: Session, market_id: int) -> Market | None:
    return db.query(Market).filter(Market.id == market_id).first()


def get_markets(db: Session) -> list[Market]:
    return db.query(Market).order_by(Market.id).all()


def create_market(db: Session, market: MarketCreate) -> Market:
    db_market = Market(**market.model_dump())
    db.add(db_market)
    db.commit()
    db.refresh(db_market)
    return db_market


def update_market(
    db: Session,
    market_id: int,
    market: MarketUpdate,
) -> Market | None:
    db_market = get_market(db, market_id)
    if db_market is None:
        return None

    for field, value in market.model_dump(exclude_unset=True).items():
        setattr(db_market, field, value)

    db.commit()
    db.refresh(db_market)
    return db_market


def delete_market(db: Session, market_id: int) -> bool:
    db_market = get_market(db, market_id)
    if db_market is None:
        return False
    db.delete(db_market)
    db.commit()
    return True


def get_grocery(db: Session, grocery_id: int) -> Grocery | None:
    return db.query(Grocery).filter(Grocery.id == grocery_id).first()


def get_groceries(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    name: str | None = None,
) -> list[Grocery]:
    query = db.query(Grocery)
    if name:
        query = query.filter(Grocery.name.ilike(f"%{name}%"))
    return query.offset(skip).limit(limit).all()


def get_grocery_items(db: Session, grocery_id: int) -> list[GroceryItem]:
    return (
        db.query(GroceryItem)
        .filter(GroceryItem.grocery_id == grocery_id)
        .order_by(GroceryItem.id)
        .all()
    )


def get_grocery_item(
    db: Session,
    grocery_id: int,
    item_id: int,
) -> GroceryItem | None:
    return (
        db.query(GroceryItem)
        .filter(
            GroceryItem.grocery_id == grocery_id,
            GroceryItem.id == item_id,
        )
        .first()
    )


def create_grocery_item(
    db: Session,
    grocery_id: int,
    item: GroceryItemCreate,
) -> GroceryItem:
    db_item = GroceryItem(grocery_id=grocery_id, **item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def update_grocery_item(
    db: Session,
    grocery_id: int,
    item_id: int,
    item: GroceryItemUpdate,
) -> GroceryItem | None:
    db_item = get_grocery_item(db, grocery_id, item_id)
    if db_item is None:
        return None

    for field, value in item.model_dump(exclude_unset=True).items():
        setattr(db_item, field, value)

    db.commit()
    db.refresh(db_item)
    return db_item


def delete_grocery_item(db: Session, grocery_id: int, item_id: int) -> bool:
    db_item = get_grocery_item(db, grocery_id, item_id)
    if db_item is None:
        return False
    db.delete(db_item)
    db.commit()
    return True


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
