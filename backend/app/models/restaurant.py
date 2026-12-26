
from sqlalchemy import Column, String, Float, Boolean, Integer, Text
from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String(20), primary_key=True)
    name = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    cuisine = Column(String(100), nullable=False, index=True)
    description = Column(Text, default="")

    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)

    rating = Column(Float, nullable=False)
    open_hours = Column(String(100))
    is_open = Column(Boolean, default=True, nullable=False)
    price_band = Column(Integer)
