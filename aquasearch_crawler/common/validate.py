VALID_STATUSES = {"on_sale", "sold_out"}


def validate_product(product):
    errors = []
    warnings = []

    # name
    name = product.get("name")

    if not name:
        errors.append("name 없음")
    elif not isinstance(name, str):
        errors.append("name이 문자열이 아님")

    # status
    status = product.get("status")

    if status not in VALID_STATUSES:
        errors.append(f"잘못된 status: {status}")

    # price
    price = product.get("price")

    if price is None:
        warnings.append("price 없음")
    elif not isinstance(price, int):
        errors.append("price가 정수가 아님")
    elif price < 0:
        errors.append("price가 0보다 작음")

    # product_url
    product_url = product.get("product_url")

    if not product_url:
        errors.append("product_url 없음")
    elif not isinstance(product_url, str):
        errors.append("product_url이 문자열이 아님")
    elif not product_url.startswith(("http://", "https://")):
        errors.append("product_url이 올바른 URL이 아님")

    # image_url
    image_url = product.get("image_url")

    if not image_url:
        errors.append("image_url 없음")
    elif not isinstance(image_url, str):
        errors.append("image_url이 문자열이 아님")
    elif not image_url.startswith(("http://", "https://")):
        errors.append("image_url이 올바른 URL이 아님")

    # categories
    if not product.get("categories"):
        warnings.append("categories 없음")

    return errors, warnings


def validate_products(products):
    valid_products = []
    invalid_products = []
    warnings = []

    for product in products:
        errors, product_warnings = validate_product(product)

        if errors:
            invalid_products.append({
                "product": product,
                "errors": errors,
            })
        else:
            valid_products.append(product)

        if product_warnings:
            warnings.append({
                "product": product,
                "warnings": product_warnings,
            })

    return valid_products, invalid_products, warnings