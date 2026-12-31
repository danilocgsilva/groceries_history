from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from ..database import Base


class Grocery(Base):
    __tablename__ = "grocery"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    items = relationship(
        "GroceryItem",
        back_populates="grocery",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Grocery(id={self.id}, name='{self.name}')>"
