from datetime import datetime, timezone


STATUS_TIMELINE = [
    (0, "PLACED"),
    (15, "ACCEPTED"),
    (30, "PREPARING"),
    (60, "OUT_FOR_DELIVERY"),
    (90, "DELIVERED")
]


def advance_order(order):
    if order.status in ["CANCELLED", "DELIVERED"]:
        return order

    now = datetime.now(timezone.utc)

    elapsed = (now - order.created_at).total_seconds()

    new_status = "PLACED"

    for seconds, status in STATUS_TIMELINE:
        if elapsed >= seconds:
            new_status = status

    if order.status != new_status:
        order.status = new_status
        order.updated_at = now

    return order
