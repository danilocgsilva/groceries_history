from pydantic import BaseModel, Field


class GroceryUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    category: str | None = Field(None, min_length=1, max_length=50)
    quantity: int | None = Field(None, ge=1)
    price: float | None = Field(None, ge=0.0)
