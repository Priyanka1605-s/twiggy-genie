from datetime import datetime, timezone, timedelta

from fastapi import HTTPException
from sqlalchemy import select

from app.config import settings
from app.models import Order, Confirmation, CartItem, Dish, Restaurant
from app.services.cart_service import (
    view_cart,
    lock_user,
    validate_dish
)
from app.guardrails.budget import requires_extra_confirmation


def validate_cart(db, user):
    cart = view_cart(db, user)

    if not cart["items"]:
        raise HTTPException(400, "Cart is empty")

    if not user.address.strip():
        raise HTTPException(400, "Delivery address is required")

    for item in cart["items"]:
        dish = db.get(Dish, item["dish_id"])
        restaurant = db.get(Restaurant, dish.restaurant_id)
        validate_dish(user, dish, restaurant)

    if cart["eta_minutes"] is None:
        raise HTTPException(400, "Delivery coordinates are required")

    return cart


def preview_order(db, user):
    user = lock_user(db, user)
    cart = validate_cart(db, user)

    confirmation = Confirmation(
        user_id=user.id,
        cart_version=user.cart_version,
        total=cart["total"],
        high_value=requires_extra_confirmation(cart["total"]),
        expires_at=datetime.now(timezone.utc) + timedelta(
            minutes=settings.CONFIRMATION_EXPIRE_MINUTES
        )
    )

    db.add(confirmation)
    db.commit()
    db.refresh(confirmation)

    return {
        "confirmation_id": confirmation.id,
        "items": cart["items"],
        "total": cart["total"],
        "budget": user.budget,
        "within_budget": cart["within_budget"],
        "eta_minutes": cart["eta_minutes"],
        "delivery_address": user.address,
        "expires_at": confirmation.expires_at.isoformat(),
        "requires_confirmation": True,
        "requires_extra_confirmation": confirmation.high_value,
        "message": (
            "Additional confirmation required for orders above Rs. 2000"
            if confirmation.high_value
            else "Please confirm before placing the order"
        )
    }


def order_response(order):
    return {
        "order_id": order.id,
        "items": order.items,
        "total": order.total,
        "status": order.status,
        "eta_minutes": order.eta_minutes,
        "delivery_address": order.delivery_address,
        "created_at": order.created_at.isoformat(),
        "updated_at": order.updated_at.isoformat()
    }


def place_order(
    db,
    user,
    confirmation_id,
    confirmed=False,
    extra_confirmed=False,
    budget_override=False
):
    user = lock_user(db, user)

    confirmation = db.scalar(
        select(Confirmation)
        .where(
            Confirmation.id == confirmation_id,
            Confirmation.user_id == user.id
        )
        .with_for_update()
    )

    if confirmation is None:
        raise HTTPException(400, "Invalid confirmation ID")

    if confirmation.used_at is not None:
        raise HTTPException(409, "Confirmation already used")

    now = datetime.now(timezone.utc)

    if confirmation.expires_at <= now:
        raise HTTPException(400, "Confirmation expired")

    if confirmation.cart_version != user.cart_version:
        raise HTTPException(409, "Cart changed. Preview again")

    if not confirmed:
        raise HTTPException(400, "Explicit confirmation required")

    cart = validate_cart(db, user)

    if confirmation.total != cart["total"]:
        raise HTTPException(409, "Order total changed. Preview again")

    if not cart["within_budget"] and not budget_override:
        raise HTTPException(400, "Order exceeds budget. Approval required")

    if requires_extra_confirmation(cart["total"]) and not extra_confirmed:
        raise HTTPException(
            400,
            "Additional confirmation required for orders above Rs. 2000"
        )

    order = Order(
        user_id=user.id,
        items=cart["items"],
        total=cart["total"],
        status="PLACED",
        eta_minutes=cart["eta_minutes"],
        delivery_address=user.address
    )

    db.add(order)

    confirmation.used_at = now

    items = db.scalars(
        select(CartItem).where(CartItem.user_id == user.id)
    ).all()

    for item in items:
        db.delete(item)

    user.cart_version += 1

    db.commit()
    db.refresh(order)

    return order_response(order)


def get_order(db, user, order_id, lock=False):
    stmt = select(Order).where(
        Order.id == order_id,
        Order.user_id == user.id
    )

    if lock:
        stmt = stmt.with_for_update()

    order = db.scalar(stmt)

    if order is None:
        raise HTTPException(404, "Order not found")

    return order


def list_orders(db, user):
    orders = db.scalars(
        select(Order)
        .where(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
    ).all()

    return [order_response(order) for order in orders]


def track_order(db, user, order_id):
    from app.services.order_simulator import advance_order

    order = get_order(db, user, order_id, lock=True)
    advance_order(order)

    db.commit()
    db.refresh(order)

    return order_response(order)


def cancel_order(db, user, order_id):
    from app.services.order_simulator import advance_order

    order = get_order(db, user, order_id, lock=True)
    advance_order(order)

    if order.status == "CANCELLED":
        return order_response(order)

    if order.status not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            400,
            "Order cannot be cancelled at its current stage"
        )

    order.status = "CANCELLED"
    order.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(order)

    return order_response(order)
