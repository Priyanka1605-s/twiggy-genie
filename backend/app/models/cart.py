
from sqlalchemy import (
    Column, String, Integer, ForeignKey,
    UniqueConstraint, CheckConstraint
)
from app.database import Base
import uuid


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    dish_id = Column(
        String(20),
        ForeignKey("dishes.id"),
        nullable=False
    )

    quantity = Column(Integer, default=1, nullable=False)

    __table_args__ = (
        UniqueConstraint("user_id", "dish_id"),
        CheckConstraint("quantity > 0", name="positive_quantity"),
    )
