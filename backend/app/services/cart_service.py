from fastapi import HTTPException
from sqlalchemy import select

from app.models import User, CartItem, Dish, Restaurant
from app.guardrails.diet import is_diet_allowed
from app.guardrails.allergens import conflicting_allergens
from app.services.eta_service import calculate_eta


def lock_user(db, user):
    return db.scalar(
        select(User)
        .where(User.id == user.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


def validate_dish(user, dish, restaurant):
    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is closed"
        )

    if restaurant.city.lower() != user.city.lower():
        raise HTTPException(
            status_code=400,
            detail="Restaurant is outside your city"
        )

    if not is_diet_allowed(user.diet, dish):
        raise HTTPException(
            status_code=400,
            detail="Dish violates your dietary preferences"
        )

    conflicts = conflicting_allergens(
        user.allergens, dish.allergens
    )

    if conflicts:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Allergen restriction violated",
                "allergens": sorted(conflicts)
            }
        )


def view_cart(db, user):
    stmt = (
        select(CartItem, Dish, Restaurant)
        .join(Dish, CartItem.dish_id == Dish.id)
        .join(
            Restaurant,
            Dish.restaurant_id == Restaurant.id
        )
        .where(CartItem.user_id == user.id)
    )

    rows = db.execute(stmt).all()

    items = []
    total = 0
    etas = []

    for cart_item, dish, restaurant in rows:
        subtotal = dish.price * cart_item.quantity
        total += subtotal

        eta = calculate_eta(
            user, restaurant, dish.prep_minutes
        )

        etas.append(eta)

        items.append({
            "cart_item_id": cart_item.id,
            "dish_id": dish.id,
            "name": dish.name,
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "quantity": cart_item.quantity,
            "unit_price": dish.price,
            "subtotal": subtotal,
            "veg_type": dish.veg_type,
            "allergens": dish.allergens,
            "eta_minutes": eta
        })

    return {
        "items": items,
        "total": total,
        "budget": user.budget,
        "within_budget": total <= user.budget,
        "cart_version": user.cart_version,
        "eta_minutes": (
            max(etas)
            if etas and all(e is not None for e in etas)
            else None
        )
    }


def add_to_cart(db, user, dish_id, quantity=1):
    if not 1 <= quantity <= 100:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 1 and 100"
        )

    user = lock_user(db, user)

    dish = db.get(Dish, dish_id)

    if dish is None:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    restaurant = db.get(
        Restaurant, dish.restaurant_id
    )

    validate_dish(user, dish, restaurant)

    item = db.scalar(
        select(CartItem).where(
            CartItem.user_id == user.id,
            CartItem.dish_id == dish_id
        )
    )

    if item:
        if item.quantity + quantity > 100:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity is 100"
            )

        item.quantity += quantity
    else:
        db.add(CartItem(
            user_id=user.id,
            dish_id=dish_id,
            quantity=quantity
        ))

    user.cart_version += 1

    db.commit()

    return view_cart(db, user)


def update_cart(db, user, dish_id, quantity):
    if not 0 <= quantity <= 100:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 0 and 100"
        )

    user = lock_user(db, user)

    item = db.scalar(
        select(CartItem).where(
            CartItem.user_id == user.id,
            CartItem.dish_id == dish_id
        )
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    if quantity == 0:
        db.delete(item)
    else:
        dish = db.get(Dish, dish_id)
        restaurant = db.get(
            Restaurant, dish.restaurant_id
        )

        validate_dish(user, dish, restaurant)
        item.quantity = quantity

    user.cart_version += 1

    db.commit()

    return view_cart(db, user)


def clear_cart(db, user):
    user = lock_user(db, user)

    items = db.scalars(
        select(CartItem).where(
            CartItem.user_id == user.id
        )
    ).all()

    for item in items:
        db.delete(item)

    user.cart_version += 1

    db.commit()

    return view_cart(db, user)
