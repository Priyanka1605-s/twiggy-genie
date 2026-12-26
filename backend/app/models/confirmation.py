
from sqlalchemy import (
    Column, String, Integer, ForeignKey,
    DateTime, Boolean
)
from datetime import datetime, timezone
from app.database import Base
import uuid


class Confirmation(Base):
    __tablename__ = "confirmations"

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

    cart_version = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)

    high_value = Column(Boolean, default=False, nullable=False)

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    used_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
