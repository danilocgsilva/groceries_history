from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..schemas.grocery_item_create import GroceryItemCreate
from ..schemas.grocery_item_response import GroceryItemResponse
from ..schemas.grocery_item_update import GroceryItemUpdate

router = APIRouter(
    prefix="/groceries/{grocery_id}/items",
    tags=["Grocery items"],
)


@router.get("/", response_model=list[GroceryItemResponse])
def read_grocery_items(grocery_id: int, db: Session = Depends(get_db)):
    if crud.get_grocery(db=db, grocery_id=grocery_id) is None:
        raise HTTPException(status_code=404, detail="Grocery not found")
    return crud.get_grocery_items(db=db, grocery_id=grocery_id)


@router.post(
    "/",
    response_model=GroceryItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_grocery_item(
    grocery_id: int,
    item: GroceryItemCreate,
    db: Session = Depends(get_db),
):
    if crud.get_grocery(db=db, grocery_id=grocery_id) is None:
        raise HTTPException(status_code=404, detail="Grocery not found")
    return crud.create_grocery_item(db=db, grocery_id=grocery_id, item=item)


@router.get("/{item_id}", response_model=GroceryItemResponse)
def read_grocery_item(
    grocery_id: int,
    item_id: int,
    db: Session = Depends(get_db),
):
    item = crud.get_grocery_item(
        db=db,
        grocery_id=grocery_id,
        item_id=item_id,
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    return item


@router.put("/{item_id}", response_model=GroceryItemResponse)
def update_grocery_item(
    grocery_id: int,
    item_id: int,
    item: GroceryItemUpdate,
    db: Session = Depends(get_db),
):
    db_item = crud.update_grocery_item(
        db=db,
        grocery_id=grocery_id,
        item_id=item_id,
        item=item,
    )
    if db_item is None:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    return db_item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grocery_item(
    grocery_id: int,
    item_id: int,
    db: Session = Depends(get_db),
):
    if not crud.delete_grocery_item(
        db=db,
        grocery_id=grocery_id,
        item_id=item_id,
    ):
        raise HTTPException(status_code=404, detail="Grocery item not found")
