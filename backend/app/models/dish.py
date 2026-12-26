
from sqlalchemy import (
    Column, String, Integer, Float,
    Boolean, JSON, ForeignKey
)
from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String(20), primary_key=True)

    restaurant_id = Column(
        String(20),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name = Column(String(255), nullable=False, index=True)
    veg_type = Column(String(20), nullable=False)
    jain_friendly = Column(Boolean, default=False, nullable=False)
    spice_level = Column(Integer)
    allergens = Column(JSON, default=list, nullable=False)

    price = Column(Integer, nullable=False)
    prep_minutes = Column(Integer, nullable=False)
    rating = Column(Float)
