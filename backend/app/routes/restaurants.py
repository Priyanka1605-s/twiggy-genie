
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.services.auth_service import get_current_user
from app.services.restaurant_service import (
    search_restaurants,
    get_menu
)


router = APIRouter(
    prefix="/api/restaurants",
    tags=["Restaurants"]
)


@router.get("/search")
def search(
    query: str | None = None,
    cuisine: str | None = None,
    max_price: int | None = Query(default=None, gt=0),
    min_rating: float | None = Query(
        default=None, ge=0, le=5
    ),
    max_eta: int | None = Query(default=None, gt=0),
    min_spice: int | None = Query(
        default=None, ge=1, le=5
    ),
    limit: int = Query(default=20, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    results = search_restaurants(
        db=db,
        user=user,
        query=query,
        cuisine=cuisine,
        max_price=max_price,
        min_rating=min_rating,
        max_eta=max_eta,
        min_spice=min_spice,
        limit=limit
    )

    return {
        "count": len(results),
        "restaurants": results
    }


@router.get("/{restaurant_id}/menu")
def menu(
    restaurant_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = get_menu(db, user, restaurant_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    return result
