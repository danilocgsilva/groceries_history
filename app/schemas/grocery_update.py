from pydantic import BaseModel, ConfigDict, Field


class GroceryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(None, min_length=1, max_length=100)
