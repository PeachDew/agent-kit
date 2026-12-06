"""Price calculation for the checkout."""


def apply_discount(price, customer):
    """Return the price after the customer's discount, rounded to cents.

    customer is a dict; its "tier" key may be missing.
    """
    tier = customer.get("tier")
    if tier == "gold":
        if price >= 100:
            discounted = price * 0.85
        else:
            discounted = price * 0.90
        return round(discounted, 2)
    elif tier == "platinum":
        if price >= 100:
            discounted = price * 0.85
        else:
            discounted = price * 0.90
        return round(discounted, 2)
    elif tier == "silver":
        return round(price * 0.95, 2)
    return round(price, 2)
