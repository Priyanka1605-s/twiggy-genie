from contextlib import contextmanager
from typing import Annotated

from fastapi import HTTPException
from pydantic import Field

from app.database import SessionLocal
from app.models import User

from app.mcp_server.server import mcp, current_user_id

from app.mcp_server.schemas import (
    SearchResponse,
    CartResponse,
    PreviewResponse,
    OrderResponse,
)

from app.services import restaurant_service
from app.services import cart_service
from app.services import order_service


@contextmanager
def authenticated_session():
    user_id = current_user_id.get()

    if not user_id:
        raise ValueError("Authentication required")

    with SessionLocal() as db:
        try:
            user = db.get(User, user_id)

            if user is None:
                raise ValueError("User not found")

            yield db, user

        except HTTPException as exc:
            db.rollback()
            raise ValueError(str(exc.detail)) from exc

        except Exception:
            db.rollback()
            raise


@mcp.tool()
def search_restaurants(
    query: str | None = None,
    cuisine: str | None = None,
    max_price: Annotated[int, Field(gt=0)] | None = None,
    min_rating: Annotated[float, Field(ge=0, le=5)] | None = None,
    max_eta: Annotated[int, Field(gt=0)] | None = None,
    min_spice: Annotated[int, Field(ge=1, le=5)] | None = None,
    limit: Annotated[int, Field(ge=1, le=50)] = 20,
) -> SearchResponse:
    """Search open restaurants and eligible dishes.

    Automatically respects the authenticated user's city,
    dietary preferences and allergens. Supports cuisine,
    price, rating, spice and delivery ETA filters.
    """
    with authenticated_session() as (db, user):
        results = restaurant_service.search_restaurants(
            db=db,
            user=user,
            query=query,
            cuisine=cuisine,
            max_price=max_price,
            min_rating=min_rating,
            max_eta=max_eta,
            min_spice=min_spice,
            limit=limit,
        )

        return SearchResponse(
            count=len(results),
            restaurants=results,
        )


@mcp.tool()
def get_menu(restaurant_id: str) -> dict:
    """Get eligible menu items for a restaurant.

    Excludes dishes that violate the user's dietary
    preferences or allergen restrictions.
    """
    with authenticated_session() as (db, user):
        result = restaurant_service.get_menu(
            db, user, restaurant_id
        )

        if result is None:
            raise ValueError("Restaurant not found")

        return result


@mcp.tool()
def add_to_cart(
    dish_id: str,
    quantity: Annotated[int, Field(ge=1, le=100)] = 1,
) -> CartResponse:
    """Add a dish to the authenticated user's cart.

    Rejects closed restaurants, incompatible diets,
    allergens and restaurants outside the user's city.
    Adding to the cart does not place an order.
    """
    with authenticated_session() as (db, user):
        result = cart_service.add_to_cart(
            db, user, dish_id, quantity
        )

        return CartResponse.model_validate(result)


@mcp.tool()
def view_cart() -> CartResponse:
    """View the authenticated user's cart and total.

    Returns items, quantities, budget status and ETA.
    """
    with authenticated_session() as (db, user):
        result = cart_service.view_cart(db, user)

        return CartResponse.model_validate(result)


@mcp.tool()
def preview_order() -> PreviewResponse:
    """Validate the cart and preview an order.

    Returns the total, delivery address, ETA and a
    short-lived confirmation ID. Does not place an order.
    Show the preview to the user and ask for confirmation.
    """
    with authenticated_session() as (db, user):
        result = order_service.preview_order(db, user)

        return PreviewResponse.model_validate(result)


@mcp.tool()
def place_order(
    confirmation_id: str,
    confirmed: bool = False,
    extra_confirmed: bool = False,
    budget_override: bool = False,
) -> OrderResponse:
    """Place an order only after explicit user approval.

    Requires a valid, unused confirmation ID from
    preview_order. Set confirmed only after user approval.

    Orders above Rs. 2000 require additional approval.
    Orders exceeding the user's budget require an
    explicit budget override. Never invent approval.
    """
    with authenticated_session() as (db, user):
        result = order_service.place_order(
            db,
            user,
            confirmation_id,
            confirmed,
            extra_confirmed,
            budget_override,
        )

        return OrderResponse.model_validate(result)


@mcp.tool()
def track_order(order_id: str) -> OrderResponse:
    """Track the authenticated user's order.

    Returns the current simulated delivery status.
    """
    with authenticated_session() as (db, user):
        result = order_service.track_order(
            db, user, order_id
        )

        return OrderResponse.model_validate(result)


@mcp.tool()
def cancel_order(order_id: str) -> OrderResponse:
    """Cancel an eligible order belonging to the user.

    Orders that have progressed beyond the allowed
    cancellation stage cannot be cancelled.
    """
    with authenticated_session() as (db, user):
        result = order_service.cancel_order(
            db, user, order_id
        )

        return OrderResponse.model_validate(result)


@mcp.tool()
def update_cart(
    dish_id: str,
    quantity: int
) -> CartResponse:
    """Set the quantity of a cart dish. Use zero to remove it."""

    from app.services.cart_service import update_cart as update_service

    with authenticated_session() as (db, user):
        return CartResponse(
            **update_service(db, user, dish_id, quantity)
        )


@mcp.tool()
def clear_cart() -> CartResponse:
    """Remove all items from the authenticated user's cart."""

    from app.services.cart_service import clear_cart as clear_service

    with authenticated_session() as (db, user):
        return CartResponse(
            **clear_service(db, user)
        )
