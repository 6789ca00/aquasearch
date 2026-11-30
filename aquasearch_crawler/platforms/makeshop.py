"""
메이크샵 공통 크롤러

목록:  /shop/shopbrand.html?type=X&xcode=001&page=1
상세:  /shop/shopdetail.html?branduid=1234

사이트 설정 예시 (sites.py):

    {
        "name": "AquaPet",
        "shop_id": 40,
        "platform": "makeshop",
        "base_url": "http://www.aquapet.co.kr",
        "categories": [
            {"name": "열대어/기타생물", "code": "002"},
        ],
        # EUC-KR 사이트면
        "encoding": "cp949",
        # 이미지만 https 로 받을 수 있으면 (http 이미지는 mixed content 로 막힐 수 있다)
        "https_images": True,
    }
"""

import re

from platforms import base


BRANDUID = re.compile(r"shopdetail\.html\?branduid=(\d+)", re.I)


def category_page_url(site, category, page_number):
    return (
        f"{site['base_url'].rstrip('/')}/shop/shopbrand.html"
        f"?type=X&xcode={category['code']}&page={page_number}"
    )


def canonical_product_url(site, branduid):
    return f"{site['base_url'].rstrip('/')}/shop/shopdetail.html?branduid={branduid}"


def parse_list_page(html, site, page_url):
    return base.parse_linked_products(
        html,
        page_url,
        BRANDUID,
        lambda branduid: canonical_product_url(site, branduid),
        site.get("sold_out_selector"),
    )


def crawl_makeshop(site):
    return base.crawl_site(site, category_page_url, parse_list_page)
