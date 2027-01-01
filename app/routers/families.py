from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..schemas.family_create import FamilyCreate
from ..schemas.family_response import FamilyResponse
from ..schemas.family_update import FamilyUpdate

router = APIRouter(prefix="/families", tags=["Family"])


@router.post("/", response_model=FamilyResponse, status_code=status.HTTP_201_CREATED)
def create_family(family: FamilyCreate, db: Session = Depends(get_db)):
    return crud.create_family(db=db, family=family)


@router.get("/", response_model=list[FamilyResponse])
def read_families(db: Session = Depends(get_db)):
    return crud.get_families(db=db)


@router.get("/{family_id}", response_model=FamilyResponse)
def read_family(family_id: int, db: Session = Depends(get_db)):
    family = crud.get_family(db=db, family_id=family_id)
    if family is None:
        raise HTTPException(status_code=404, detail="Family not found")
    return family


@router.put("/{family_id}", response_model=FamilyResponse)
def update_family(
    family_id: int,
    family: FamilyUpdate,
    db: Session = Depends(get_db),
):
    db_family = crud.update_family(db=db, family_id=family_id, family=family)
    if db_family is None:
        raise HTTPException(status_code=404, detail="Family not found")
    return db_family


@router.delete("/{family_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_family(family_id: int, db: Session = Depends(get_db)):
    if not crud.delete_family(db=db, family_id=family_id):
        raise HTTPException(status_code=404, detail="Family not found")
