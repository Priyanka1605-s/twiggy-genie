
from sqlalchemy import (
    Column, String, Integer, JSON,
    ForeignKey, DateTime
)
from datetime import datetime, timezone
from app.database import Base
import uuid


class Order(Base):
    __tablename__ = "orders"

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

    items = Column(JSON, nullable=False)
    total = Column(Integer, nullable=False)
    status = Column(String(30), default="PLACED", nullable=False)
    eta_minutes = Column(Integer, nullable=False)
    delivery_address = Column(String(500), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
