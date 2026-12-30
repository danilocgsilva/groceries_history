from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..schemas.grocery_create import GroceryCreate
from ..schemas.grocery_response import GroceryResponse
from ..schemas.grocery_update import GroceryUpdate

router = APIRouter(prefix="/groceries", tags=["Groceries"])


@router.post("/", response_model=GroceryResponse, status_code=status.HTTP_201_CREATED)
def create_grocery(grocery: GroceryCreate, db: Session = Depends(get_db)):
    return crud.create_grocery(db=db, grocery=grocery)


@router.get("/", response_model=list[GroceryResponse])
def read_groceries(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: str | None = None,
    name: str | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_groceries(
        db=db,
        skip=skip,
        limit=limit,
        category=category,
        name=name,
    )


@router.get("/{grocery_id}", response_model=GroceryResponse)
def read_grocery(grocery_id: int, db: Session = Depends(get_db)):
    grocery = crud.get_grocery(db=db, grocery_id=grocery_id)
    if grocery is None:
        raise HTTPException(status_code=404, detail="Grocery not found")
    return grocery


@router.put("/{grocery_id}", response_model=GroceryResponse)
def update_grocery(
    grocery_id: int,
    grocery: GroceryUpdate,
    db: Session = Depends(get_db),
):
    db_grocery = crud.update_grocery(db=db, grocery_id=grocery_id, grocery=grocery)
    if db_grocery is None:
        raise HTTPException(status_code=404, detail="Grocery not found")
    return db_grocery


@router.delete("/{grocery_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grocery(grocery_id: int, db: Session = Depends(get_db)):
    if not crud.delete_grocery(db=db, grocery_id=grocery_id):
        raise HTTPException(status_code=404, detail="Grocery not found")
