
import math


def distance_km(lat1, lng1, lat2, lng2):
    radius = 6371

    lat1, lng1, lat2, lng2 = map(
        math.radians,
        [lat1, lng1, lat2, lng2]
    )

    dlat = lat2 - lat1
    dlng = lng2 - lng1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlng / 2) ** 2
    )

    return radius * 2 * math.asin(
        math.sqrt(min(1, max(0, a)))
    )


def calculate_eta(user, restaurant, prep_minutes):
    if user.lat is None or user.lng is None:
        return None

    distance = distance_km(
        user.lat,
        user.lng,
        restaurant.lat,
        restaurant.lng
    )

    road_distance = distance * 1.3
    travel_minutes = (road_distance / 25) * 60

    return math.ceil(
        prep_minutes + travel_minutes + 5
    )
