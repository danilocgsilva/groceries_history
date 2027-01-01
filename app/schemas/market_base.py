from pydantic import BaseModel, ConfigDict, Field


class MarketBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
