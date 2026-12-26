from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.order_service import (
    preview_order,
    place_order,
    track_order,
    cancel_order,
    list_orders
)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    confirmed: bool = False
    extra_confirmed: bool = False
    budget_override: bool = False


@router.post("/preview")
def preview(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return preview_order(db, user)


@router.post("/place")
def place(
    data: PlaceOrderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return place_order(
        db,
        user,
        data.confirmation_id,
        data.confirmed,
        data.extra_confirmed,
        data.budget_override
    )


@router.get("")
def history(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return {"orders": list_orders(db, user)}


@router.get("/{order_id}/track")
def track(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return track_order(db, user, order_id)


@router.post("/{order_id}/cancel")
def cancel(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cancel_order(db, user, order_id)
