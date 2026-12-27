from app.database import SessionLocal
from app.models import Dish
from app.guardrails.conversation_budget import (
    enforce_conversation_budget
)


async def validate_budget(session, name, arguments, limit):

    if limit is None:
        return

    if name == "search_restaurants":
        requested = arguments.get("max_price") or limit
        arguments["max_price"] = min(requested, limit)
        return

    if name not in {
        "add_to_cart",
        "update_cart",
        "preview_order"
    }:
        return

    result = await session.call_tool(
        "view_cart",
        arguments={}
    )

    if result.isError or result.structuredContent is None:
        raise ValueError("Unable to verify cart budget")

    cart = result.structuredContent
    total = cart["total"]

    if name == "preview_order":
        enforce_conversation_budget(total, limit)
        return

    dish_id = arguments["dish_id"]
    quantity = arguments.get("quantity", 1)

    with SessionLocal() as db:
        dish = db.get(Dish, dish_id)

        if dish is None:
            raise ValueError("Dish not found")

        price = dish.price

    if name == "add_to_cart":
        new_total = total + price * quantity

    else:
        old_subtotal = sum(
            item["subtotal"]
            for item in cart["items"]
            if item["dish_id"] == dish_id
        )

        new_total = total - old_subtotal + price * quantity

    # Allow reductions even if the cart is already over budget.
    if new_total <= total:
        return

    enforce_conversation_budget(new_total, limit)
