from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import crud
from ..database import get_db
from ..schemas.market_create import MarketCreate
from ..schemas.market_response import MarketResponse
from ..schemas.market_update import MarketUpdate

router = APIRouter(prefix="/markets", tags=["Market"])


@router.post("/", response_model=MarketResponse, status_code=status.HTTP_201_CREATED)
def create_market(market: MarketCreate, db: Session = Depends(get_db)):
    return crud.create_market(db=db, market=market)


@router.get("/", response_model=list[MarketResponse])
def read_markets(db: Session = Depends(get_db)):
    return crud.get_markets(db=db)


@router.get("/{market_id}", response_model=MarketResponse)
def read_market(market_id: int, db: Session = Depends(get_db)):
    market = crud.get_market(db=db, market_id=market_id)
    if market is None:
        raise HTTPException(status_code=404, detail="Market not found")
    return market


@router.put("/{market_id}", response_model=MarketResponse)
def update_market(
    market_id: int,
    market: MarketUpdate,
    db: Session = Depends(get_db),
):
    db_market = crud.update_market(db=db, market_id=market_id, market=market)
    if db_market is None:
        raise HTTPException(status_code=404, detail="Market not found")
    return db_market


@router.delete("/{market_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_market(market_id: int, db: Session = Depends(get_db)):
    if not crud.delete_market(db=db, market_id=market_id):
        raise HTTPException(status_code=404, detail="Market not found")
