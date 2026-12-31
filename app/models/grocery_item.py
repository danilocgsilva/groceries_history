from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from ..database import Base


class GroceryItem(Base):
    __tablename__ = "grocery_item"

    id = Column(Integer, primary_key=True)
    grocery_id = Column(
        Integer,
        ForeignKey("grocery.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = Column(String(100), nullable=False)
    grocery = relationship("Grocery", back_populates="items")

    def __repr__(self) -> str:
        return f"<GroceryItem(id={self.id}, grocery_id={self.grocery_id}, name='{self.name}')>"
