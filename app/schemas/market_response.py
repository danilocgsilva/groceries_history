from datetime import datetime

from pydantic import ConfigDict

from .market_base import MarketBase


class MarketResponse(MarketBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
