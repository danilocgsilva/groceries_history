from pydantic import BaseModel, ConfigDict, Field


class GroceryItemBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=100)
