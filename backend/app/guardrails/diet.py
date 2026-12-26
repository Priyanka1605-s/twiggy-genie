
def is_diet_allowed(user_diet, dish):
    diet = user_diet.strip().lower()
    veg_type = dish.veg_type.strip().lower()

    if diet == "jain":
        return veg_type == "veg" and dish.jain_friendly

    if diet == "veg":
        return veg_type == "veg"

    if diet == "eggetarian":
        return veg_type in ("veg", "egg")

    if diet == "nonveg":
        return veg_type in ("veg", "egg", "nonveg")

    return False
