"""
영카트(그누보드) 공통 크롤러

목록:  /shop/list.php?ca_id=10&page=1
상세:  /shop/item.php?it_id=1356078229

사이트 설정 예시 (sites.py):

    {
        "name": "SinbiAqua",
        "shop_id": 50,
        "platform": "youngcart",
        "base_url": "https://www.sinbiaqua.co.kr",
        "categories": [
            {"name": "열대어", "code": "10"},
        ],
    }
"""

import re

from platforms import base


# 스킨에 따라 /sub/product_detail.php?it_id= 처럼 상세 경로가 다르다
IT_ID = re.compile(r"(?:item|product_detail)\.php\?it_id=(\w+)", re.I)


def category_page_url(site, category, page_number):
    return (
        f"{site['base_url'].rstrip('/')}/shop/list.php"
        f"?ca_id={category['code']}&page={page_number}"
    )


def canonical_product_url(site, it_id):
    return f"{site['base_url'].rstrip('/')}/shop/item.php?it_id={it_id}"


def parse_list_page(html, site, page_url):
    return base.parse_linked_products(
        html,
        page_url,
        IT_ID,
        lambda it_id: canonical_product_url(site, it_id),
        site.get("sold_out_selector"),
    )


def crawl_youngcart(site):
    return base.crawl_site(site, category_page_url, parse_list_page)
