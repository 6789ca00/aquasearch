"""
고도몰 공통 크롤러 (고도몰5 / 구버전 e나무)

목록 페이지가 서버 렌더링이라 HTTP 요청만으로 수집한다.

사이트 설정 예시 (sites.py):

    {
        "name": "AquaMarket",
        "shop_id": 20,
        "platform": "godomall",
        "base_url": "https://www.aquamarket.co.kr",
        "categories": [
            {"name": "생물", "code": "003"},
            # 분류 대신 브랜드로만 메뉴가 구성된 몰
            {"name": "Red Sea", "code": "001", "param": "brandCd"},
        ],
        # 구버전(/shop/goods/..., EUC-KR) 이면
        "legacy": True,
        "encoding": "cp949",
    }
"""

import re

from platforms import base


GOODS_NO = re.compile(r"goods_view\.php\?goodsNo=(\d+)", re.I)


# ============================================================
# 1. URL
# ============================================================

def goods_path(site):
    return "/shop/goods" if site.get("legacy") else "/goods"


def category_page_url(site, category, page_number):
    key = category.get("param") or ("category" if site.get("legacy") else "cateCd")

    return (
        f"{site['base_url'].rstrip('/')}{goods_path(site)}/goods_list.php"
        f"?{key}={category['code']}&page={page_number}"
    )


def canonical_product_url(site, goods_no):
    key = "goodsno" if site.get("legacy") else "goodsNo"

    return (
        f"{site['base_url'].rstrip('/')}{goods_path(site)}/goods_view.php"
        f"?{key}={goods_no}"
    )


# ============================================================
# 2. 파싱
# ============================================================

def parse_list_page(html, site, page_url):
    return base.parse_linked_products(
        html,
        page_url,
        GOODS_NO,
        lambda goods_no: canonical_product_url(site, goods_no),
        site.get("sold_out_selector"),
    )


# ============================================================
# 3. 크롤링
# ============================================================

def crawl_godomall(site):
    return base.crawl_site(site, category_page_url, parse_list_page)
