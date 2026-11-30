def normalize_price(price):
    if price is None:
        return None

    if isinstance(price, int):
        return price

    price = (
        price
        .replace(",", "")
        .replace("원", "")
        .replace("won", "")
        .strip()
    )

    try:
        return int(price)
    except ValueError:
        return None

def normalize_product(product):
    return {
        "name": product.get("name"),
        "status": product.get("status"),
        "price": normalize_price(product.get("price")),
        "product_url": product.get("product_url"),
        "image_url": product.get("image_url"),
        "categories": product.get("categories") or [],
    }


def normalize_products(products):
    return [
        normalize_product(product)
        for product in products
    ]