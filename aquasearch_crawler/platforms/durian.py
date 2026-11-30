"""
두리안 쇼핑몰 솔루션 크롤러 (신세계수족관)

목록:  /?act=shop.goods_list&GC=GD00&list_num=100&page=1
상세:  /?act=shop.goods_view&CM=1486

상위 분류(GD00) 목록에 하위 분류(GD0005 ...) 상품이 모두 나오므로
상위 분류만 수집한다.

사이트 설정 예시 (sites.py):

    {
        "name": "Shinsegae Aquarium",
        "shop_id": 38,
        "platform": "durian",
        "base_url": "https://www.wpet.co.kr",
        "categories": [
            {"name": "열대어", "code": "GD00"},
        ],
    }
"""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from platforms import base


CM = re.compile(r"goods_view&(?:amp;)?CM=(\d+)")
LIST_NUM = 100          # 한 페이지 상품 수 (사이트 최대값)


# ============================================================
# 1. URL
# ============================================================

def category_page_url(site, category, page_number):
    return (
        f"{site['base_url'].rstrip('/')}/?act=shop.goods_list"
        f"&GC={category['code']}&list_num={LIST_NUM}&page={page_number}"
    )


def canonical_product_url(site, cm):
    """목록 링크의 GC(분류) 값은 빼고 상품 번호만 남긴다."""
    return f"{site['base_url'].rstrip('/')}/?act=shop.goods_view&CM={cm}"


# ============================================================
# 2. 파싱
# ============================================================

def parse_sold_out(block):
    # 구매 불가 상품은 can_buy="0", 품절 아이콘은 icon_out.gif
    if block.select_one('[can_buy="0"]'):
        return True

    return block.find("img", src=re.compile(r"icon_out")) is not None


def parse_list_page(html, site, page_url):
    soup = BeautifulSoup(html, "html.parser")
    products = {}

    for block in soup.select(".good_block"):
        link = block.select_one(".good_name a")

        if not link:
            continue

        match = CM.search(link.get("href", ""))

        if not match or match.group(1) in products:
            continue

        name = base.clean_text(link.get("title") or link.get_text(" "))

        if not name:
            continue

        image = base.image_src(block.select_one(".ui_shop_good_list img"))
        price = base.last_price(block.select(".price"))

        products[match.group(1)] = {
            "name": name,
            "status": "sold_out" if parse_sold_out(block) else "on_sale",
            "price": price if price is None or price < base.MAX_PRICE else None,
            "product_url": canonical_product_url(site, match.group(1)),
            "image_url": urljoin(page_url, image) if image else None,
        }

    return products


# ============================================================
# 3. 크롤링
# ============================================================

def crawl_durian(site):
    return base.crawl_site(site, category_page_url, parse_list_page)
