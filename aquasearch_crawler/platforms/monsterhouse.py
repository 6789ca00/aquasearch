"""
몬스터하우스 크롤러 (cdnpro 계열 쇼핑몰 솔루션)

목록:  /category/1  (상품은 세션 토큰이 필요한 POST /category/load 로만 내려온다)
상세:  /products/392

목록 API 는 쓰지 않고, 상세 페이지를 상품 번호 1번부터 차례로 연다.
상세 HTML 의 SHOP.PRODUCTS_OPTIONS 에 상품명·가격·품절·분류가 모두 있다.
없는 번호는 84바이트짜리 빈 응답이다.

사이트 설정 예시 (sites.py):

    {
        "name": "Monster House",
        "shop_id": 74,
        "platform": "monsterhouse",
        "base_url": "http://monsterhouse.kr",
        # 상세 페이지의 category_code → AquaSearch 분류
        "categories": [
            {"name": "다트니오&시클리드", "code": "1", "category": ["생물"]},
        ],
    }
"""

import json
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from platforms import base


PRODUCTS_OPTIONS = re.compile(r"SHOP\.PRODUCTS_OPTIONS\s*=\s*")
# 마지막으로 찾은 상품 뒤로 이만큼 연속으로 비면 끝으로 본다
MAX_MISSES = 100


# ============================================================
# 1. URL
# ============================================================

def product_page_url(site, product_id):
    return f"{site['base_url'].rstrip('/')}/products/{product_id}"


# ============================================================
# 2. 파싱
# ============================================================

def parse_products_options(html):
    match = PRODUCTS_OPTIONS.search(html)

    if not match:
        return None

    options, _ = json.JSONDecoder().raw_decode(html, match.end())
    return options


def parse_product_page(html, site, product_id):
    """
    상품 하나를 돌려준다. 없는 번호·숨긴 상품·분류를 모르는 상품은 None.
    """
    options = parse_products_options(html)

    if not options or not options.get("onoff") or options.get("productoff"):
        return None

    categories = {category["code"]: category for category in site["categories"]}
    category = categories.get(str(options.get("category_code")))

    if not category:
        print(f"  - 모르는 분류 {options.get('category_code')} ({options.get('category_title')}): {product_id}")
        return None

    name = base.clean_text(options.get("title"))

    if not name:
        return None

    price = None if options.get("open_price") else base.parse_number(options.get("show_sale_price"))
    url = product_page_url(site, product_id)

    return {
        "name": name,
        "status": "sold_out" if options.get("soldout") else "on_sale",
        "price": price if price is None or price < base.MAX_PRICE else None,
        "product_url": url,
        "image_url": parse_image(html, url),
        "categories": list(category["category"]),
    }


def parse_image(html, page_url):
    image = BeautifulSoup(html, "html.parser").find("meta", property="og:image")
    src = image.get("content") if image else None

    if not src:
        return None

    # //themonster.cdnpro.kr/... → https
    return urljoin("https:", src) if src.startswith("//") else urljoin(page_url, src)


# ============================================================
# 3. 크롤링
# ============================================================

def crawl_monsterhouse(site):
    products = []
    product_id = 0
    misses = 0

    with base.create_client() as client:
        while misses < site.get("max_misses", MAX_MISSES):
            product_id += 1
            html = base.fetch(client, product_page_url(site, product_id), site.get("encoding"))

            # 숨긴 상품·모르는 분류도 번호는 있는 것이므로 빈 번호로 세지 않는다
            if not PRODUCTS_OPTIONS.search(html):
                misses += 1
                continue

            misses = 0
            product = parse_product_page(html, site, product_id)

            if product:
                products.append(product)

            if product_id % 50 == 0:
                print(f"  [{product_id}번까지] 상품 {len(products)}개")

    print(f"마지막 확인 번호 {product_id} / 상품 {len(products)}개")
    return products
