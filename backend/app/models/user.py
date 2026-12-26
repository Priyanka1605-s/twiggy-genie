
from sqlalchemy import Column, String, Integer, Float, JSON
from app.database import Base
import uuid


class User(Base):
    __tablename__ = "users"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    name = Column(String(100), nullable=False)
    diet = Column(String(20), default="nonveg", nullable=False)
    allergens = Column(JSON, default=list, nullable=False)
    budget = Column(Integer, default=500, nullable=False)

    address = Column(String(500), default="")
    city = Column(String(100), default="Bengaluru")
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)

    cart_version = Column(Integer, default=0, nullable=False)
