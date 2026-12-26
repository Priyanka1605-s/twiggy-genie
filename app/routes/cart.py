
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.cart_service import (
    add_to_cart,
    view_cart,
    update_cart,
    clear_cart
)

router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)


class AddCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=100)


class UpdateCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(ge=0, le=100)


@router.get("")
def get_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return view_cart(db, user)


@router.post("/add")
def add_item(
    data: AddCartRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return add_to_cart(
        db, user, data.dish_id, data.quantity
    )


@router.patch("/update")
def update_item(
    data: UpdateCartRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_cart(
        db, user, data.dish_id, data.quantity
    )


@router.delete("/clear")
def empty_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return clear_cart(db, user)
