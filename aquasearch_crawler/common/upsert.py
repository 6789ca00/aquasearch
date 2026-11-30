from datetime import datetime, timezone


def fetch_category_ids(supabase):
    """categories 테이블: {"생물": 1, "수조": 2, ...}"""
    response = supabase.table("categories").select("id, name").execute()

    return {row["name"]: row["id"] for row in response.data}


def to_category_ids(names, category_ids):
    unknown = [name for name in names if name not in category_ids]

    # sites.py 오타 등으로 DB에 없는 이름이면 저장하지 않고 멈춘다
    if unknown:
        raise ValueError(f"categories 테이블에 없는 카테고리: {unknown}")

    return [category_ids[name] for name in names]


def upsert_products(supabase, shop_id, products):
    rows = []

    crawled_at = datetime.now(timezone.utc).isoformat()
    category_ids = fetch_category_ids(supabase)

    for product in products:
        row = {
            "shop_id": shop_id,
            "name": product["name"],
            "status": product["status"],
            "price": product["price"],
            "product_url": product["product_url"],
            "image_url": product["image_url"],
            "category_ids": to_category_ids(product["categories"], category_ids),
            "last_crawled_at": crawled_at,
        }

        rows.append(row)

    if not rows:
        return []

    response = (
        supabase
        .table("shop_products")
        .upsert(
            rows,
            on_conflict="shop_id,product_url"
        )
        .execute()
    )

    return response.data
