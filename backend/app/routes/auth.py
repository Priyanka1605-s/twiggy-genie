
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services.auth_service import (
    create_user,
    authenticate_user,
    get_current_user
)
from app.utils.security import create_access_token


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class SignupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdate(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"] | None = None
    allergens: list[str] | None = None
    budget: int | None = Field(default=None, gt=0)
    address: str | None = Field(default=None, max_length=500)
    city: str | None = Field(default=None, max_length=100)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)


def user_response(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": user.budget,
        "address": user.address,
        "city": user.city,
        "lat": user.lat,
        "lng": user.lng
    }


@router.post("/signup", status_code=201)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    user = create_user(
        db, data.email, data.password, data.name
    )

    return {
        "token": create_access_token(user.id),
        "token_type": "bearer",
        "user": user_response(user)
    }


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, data.email, data.password)

    return {
        "token": create_access_token(user.id),
        "token_type": "bearer",
        "user": user_response(user)
    }


@router.get("/me")
def get_profile(user: User = Depends(get_current_user)):
    return user_response(user)


@router.patch("/profile")
def update_profile(
    data: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updates = data.model_dump(exclude_none=True)

    if "allergens" in updates:
        updates["allergens"] = sorted({
            item.strip().lower()
            for item in updates["allergens"]
            if item.strip()
        })

    for key, value in updates.items():
        setattr(user, key, value)

    # Invalidate existing order confirmations.
    user.cart_version += 1

    db.commit()
    db.refresh(user)

    return user_response(user)
