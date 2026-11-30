"""
아임웹 공통 크롤러

아임웹 쇼핑 목록은 상품마다 data-product-properties 에
{idx, name, price, image_url} JSON 을 담아 서버에서 내려준다.
한 페이지에 쇼케이스 위젯이 섞여 있을 수 있지만 idx 로 중복 제거되고,
새 상품이 더 나오지 않으면 페이지 넘김을 멈춘다.

사이트 설정 예시 (sites.py):

    {
        "name": "SutoryAqua",
        "shop_id": 30,
        "platform": "imweb",
        "base_url": "https://sutoryaqua.com",
        "categories": [
            {"name": "관상어", "path": "/fish"},
        ],
    }
"""

import json

from bs4 import BeautifulSoup

from platforms import base


def category_page_url(site, category, page_number):
    return f"{site['base_url'].rstrip('/')}{category['path'].rstrip('/')}/?page={page_number}"


def canonical_product_url(site, idx):
    return f"{site['base_url'].rstrip('/')}/shop_view/?idx={idx}"


def parse_list_page(html, site, page_url):
    soup = BeautifulSoup(html, "html.parser")
    products = {}

    for item in soup.select("._shop_item[data-product-properties]"):
        try:
            data = json.loads(item["data-product-properties"])
        except json.JSONDecodeError:
            continue

        idx = data.get("idx")

        if idx is None or idx in products:
            continue

        sold_out = item.select_one(".prod_icon.sold_out, .sold_out")

        products[idx] = {
            "name": base.clean_text(data.get("name")),
            "status": "sold_out" if sold_out else "on_sale",
            "price": base.parse_number(data.get("price")),
            "product_url": canonical_product_url(site, idx),
            "image_url": data.get("image_url"),
        }

    return products


def crawl_imweb(site):
    return base.crawl_site(site, category_page_url, parse_list_page)
