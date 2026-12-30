from datetime import datetime

from pydantic import ConfigDict

from .grocery_base import GroceryBase


class GroceryResponse(GroceryBase):
    id: int
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
