
import uuid
import secrets
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.utils.security import (
    hash_password,
    create_access_token
)


router = APIRouter(prefix="/api/eval", tags=["Evaluation"])


CITY_COORDINATES = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567)
}


class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: Literal[
        "Bengaluru", "Mumbai", "Delhi",
        "Hyderabad", "Chennai", "Pune"
    ]
    budget: int = Field(default=500, gt=0)


@router.post("/token")
def generate_eval_token(
    data: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    lat, lng = CITY_COORDINATES[data.city]

    user = User(
        email=f"eval-{uuid.uuid4().hex}@twiggy.example",
        name="Evaluation User",
        password_hash=hash_password(secrets.token_hex(32)),
        diet=data.diet,
        allergens=sorted({
            item.strip().lower()
            for item in data.allergens
            if item.strip()
        }),
        budget=data.budget,
        city=data.city,
        address=f"Evaluation address, {data.city}",
        lat=lat,
        lng=lng
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "token": create_access_token(user.id)
    }
