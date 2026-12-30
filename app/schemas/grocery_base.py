from pydantic import BaseModel, Field


class GroceryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=50)
    quantity: int = Field(1, ge=1)
    price: float = Field(0.0, ge=0.0)
