from pydantic import ConfigDict

from .grocery_item_base import GroceryItemBase


class GroceryItemResponse(GroceryItemBase):
    id: int
    grocery_id: int

    model_config = ConfigDict(from_attributes=True)
