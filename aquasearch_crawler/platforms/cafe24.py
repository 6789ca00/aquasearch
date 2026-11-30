"""
Cafe24 공통 크롤러

Cafe24 상품 목록 페이지는 서버에서 HTML을 완성해서 내려주기 때문에
브라우저(Playwright) 없이 HTTP 요청만으로 수집한다.

사이트 설정 예시 (sites.py):

    {
        "name": "Healing Aqua",
        "shop_id": 1,
        "platform": "cafe24",
        "base_url": "https://healingaqua.co.kr",
        "categories": [
            {"name": "열대어", "cate_no": 238},
        ],
        # 선택: 기본 품절 판정 외에 추가로 볼 CSS 선택자
        "sold_out_selector": ".soldout_icon",
    }
"""

import re
import time
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from platforms import base


USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)

REQUEST_DELAY = 0.5     # 요청 간 대기 (초)
MAX_RETRIES = 3
MAX_PAGES = 300         # 카테고리당 안전 상한

ITEM_SELECTOR = 'li[id^="anchorBoxId_"]'
# 구형 스킨: anchorBoxId 없이 목록 li 만 있다
LEGACY_ITEM_SELECTOR = ".xans-product-listnormal li.xans-record-"
NAME_SELECTORS = [
    ".description .name a",
    ".df-prl-name",
    ".df-prl__name",
    ".name a",
    ".product_name a",
    "a.name",
]
PRODUCT_NO_PATTERNS = [
    re.compile(r"[?&]product_no=(\d+)"),
    re.compile(r"/product/[^/]+/(\d+)(?:/|$)"),
]
PRODUCT_IMAGE_SRC = re.compile(r"/web/product/")
SOLD_OUT_SRC = re.compile(r"sold_?out|sellout", re.I)
NUMBER = re.compile(r"\d[\d,]*")

# 가격 라벨 우선순위: 할인 판매가가 있으면 그것을, 없으면 판매가
PRICE_LABELS = ["할인판매가", "판매가"]


# ============================================================
# 1. HTTP
# ============================================================

def create_client():
    return httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=20,
        follow_redirects=True,
    )


def fetch(client, url):
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.get(url)
            response.raise_for_status()
            time.sleep(REQUEST_DELAY)
            return response.text

        except httpx.HTTPError as error:
            last_error = error
            print(f"  - 요청 실패 ({attempt}/{MAX_RETRIES}): {url} / {error}")
            time.sleep(REQUEST_DELAY * attempt * 2)

    raise last_error


# ============================================================
# 2. 파싱
# ============================================================

def canonical_product_url(base_url, product_no):
    """
    Cafe24 상품 링크에는 카테고리 정보가 섞여 있다.
      /product/이름/637/category/279/display/1/
      /product/detail.html?product_no=4750&cate_no=238&display_group=1
    같은 상품이 카테고리마다 다른 주소가 되지 않도록 product_no만 남긴다.
    """
    return f"{base_url.rstrip('/')}/product/detail.html?product_no={product_no}"


def parse_number(text):
    if not text:
        return None

    match = NUMBER.search(text)

    if not match:
        return None

    return int(match.group().replace(",", ""))


def parse_name(item, name_selector=None):
    selectors = [name_selector] if name_selector else []

    for selector in selectors + NAME_SELECTORS:
        element = item.select_one(selector)

        if not element:
            continue

        # "상품명 :" 같은 숨김 라벨 제거
        for hidden in element.select(".displaynone, .title"):
            hidden.decompose()

        name = element.get_text(" ", strip=True)
        name = re.sub(r"^상품명\s*:\s*", "", name)
        name = re.sub(r"\s+", " ", name).strip()

        if name:
            return name

    image = item.select_one('img[id^="eListPrdImage"]')

    if image and image.get("alt"):
        return image["alt"].strip()

    return None


def parse_spec(item):
    """
    .spec 영역의 "라벨 : 값" 목록을 dict로 만든다.
    예) {"소비자가": "12,000원", "판매가": "8,000원"}
    """
    spec = {}

    # 스킨에 따라 목록 칸 정보가 li 가 아니라 p 줄인 곳도 있다 (예: 파랑바다)
    for row in item.select(".spec li, ul.spec > li, .xans-product-listitem li, .xans-product-listitem > p"):
        text = row.get_text(" ", strip=True)

        if ":" not in text:
            continue

        label, value = text.split(":", 1)
        label = re.sub(r"\s+", "", label)

        spec.setdefault(label, value.strip())

    return spec


def is_struck(element):
    for node in [element, *element.parents]:
        if node.name in ("s", "del", "strike"):
            return True

        if "line-through" in (node.get("style") or ""):
            return True

    return False


def parse_selected_price(item, price_selector):
    """사이트별 가격 선택자: 취소선이 아닌 마지막 금액"""
    price = None

    for element in item.select(price_selector):
        for text_node in element.find_all(string=NUMBER):
            if not is_struck(text_node.parent):
                price = parse_number(text_node) or price

    return price


def parse_price(item, spec, price_selector=None):
    # 0) 사이트 설정에 가격 선택자가 있으면 그것을 따른다
    if price_selector:
        return parse_selected_price(item, price_selector)

    # 1) 할인판매가가 표시되어 있으면 실제 구매 가격이므로 최우선
    if "할인판매가" in spec:
        price = parse_number(spec["할인판매가"])

        if price is not None:
            return price

    # 2) ec-data-price 속성 (스킨에 따라 존재)
    element = item.select_one("[ec-data-price]")

    if element:
        price = parse_number(element.get("ec-data-price"))

        if price is not None:
            return price

    # 3) "판매가" 라벨 텍스트
    for label in PRICE_LABELS:
        if label in spec:
            price = parse_number(spec[label])

            if price is not None:
                return price

    # 4) df-prl 스킨 / 구형 스킨
    for selector in (".product_price", ".price"):
        element = item.select_one(selector)

        if element:
            price = parse_number(element.get_text())

            if price is not None:
                return price

    return None


def parse_sold_out(item, spec, sold_out_selector=None):
    for image in item.select("img"):
        if image.get("id", "").startswith("eListPrdImage"):
            continue

        if "품절" in (image.get("alt") or ""):
            return True

        if SOLD_OUT_SRC.search(image.get("src") or ""):
            return True

    if "품절" in spec.get("재고수량", ""):
        return True

    if sold_out_selector and item.select_one(sold_out_selector):
        return True

    return False


def parse_image(item, base_url):
    image = (
        item.select_one('img[id^="eListPrdImage"]')
        or item.select_one("img.thumb")
        or item.find("img", src=PRODUCT_IMAGE_SRC)
        or item.select_one(".thumbnail img")
    )

    if not image:
        return None

    for attribute in ("ec-data-src", "data-src", "data-original", "src"):
        src = image.get(attribute)

        if src and not src.startswith("data:"):
            return urljoin(base_url + "/", src)

    return None


def extract_product_no(url):
    for pattern in PRODUCT_NO_PATTERNS:
        match = pattern.search(url or "")

        if match:
            return match.group(1)

    return None


def list_items(soup):
    """(item, product_no) 목록. anchorBoxId 가 없는 구형 스킨은 링크에서 상품번호를 읽는다."""
    items = soup.select(ITEM_SELECTOR)

    if items:
        return [(item, item["id"].removeprefix("anchorBoxId_")) for item in items]

    result = []

    for item in soup.select(LEGACY_ITEM_SELECTOR):
        link = item.find("a", href=re.compile(r"product_no=|/product/"))

        if link:
            result.append((item, extract_product_no(link["href"])))

    return result


def parse_list_page(html, site):
    """목록 페이지 HTML → {product_no: product}"""

    base_url = site["base_url"].rstrip("/")
    soup = BeautifulSoup(html, "html.parser")
    products = {}

    for item, product_no in list_items(soup):
        if not product_no or not product_no.isdigit() or product_no in products:
            continue

        spec = parse_spec(item)
        sold_out = parse_sold_out(item, spec, site.get("sold_out_selector"))

        products[product_no] = {
            "name": parse_name(item, site.get("name_selector")),
            "status": "sold_out" if sold_out else "on_sale",
            "price": parse_price(item, spec, site.get("price_selector")),
            "product_url": canonical_product_url(base_url, product_no),
            "image_url": parse_image(item, base_url),
        }

    return products


# ============================================================
# 3. 크롤링
# ============================================================

def category_page_url(base_url, cate_no, page_number):
    return (
        f"{base_url.rstrip('/')}/product/list.html"
        f"?cate_no={cate_no}&page={page_number}"
    )


def crawl_category(client, site, category, products):
    """
    페이지를 1부터 넘기다가
      - 상품이 하나도 없거나
      - 새로 나온 상품이 없으면 (추천 상품 영역만 반복되는 경우)
    멈춘다.
    """
    added = 0

    for page_number in range(1, MAX_PAGES + 1):
        url = category_page_url(site["base_url"], category["cate_no"], page_number)
        page_products = parse_list_page(fetch(client, url), site)

        new_numbers = base.add_page_products(products, page_products, category)

        print(
            f"  [{category['name']} {page_number}p] "
            f"상품 {len(page_products)}개 / 신규 {len(new_numbers)}개"
        )

        if not new_numbers:
            break

        added += len(new_numbers)

    return added


def crawl_cafe24(site):
    products = {}
    failed = []

    with create_client() as client:
        for category in site["categories"]:
            print(f"\n===== {category['name']} (cate_no={category['cate_no']}) =====")

            try:
                added = crawl_category(client, site, category, products)
                print(f"[{category['name']}] 신규 {added}개 / 누적 {len(products)}개")

            except Exception as error:
                failed.append(category["name"])
                print(f"[{category['name']}] 실패: {error}")

    if failed:
        print(f"\n실패한 카테고리: {', '.join(failed)}")

        if len(failed) == len(site["categories"]):
            raise RuntimeError(f"{site['name']}: 모든 카테고리 수집 실패")

    return list(products.values())


# ============================================================
# 4. 카테고리 조회 (사이트 설정 작성용)
# ============================================================

def fetch_categories(base_url):
    """
    Cafe24 분류 트리: [{cate_no, parent_cate_no, name, ...}, ...]
    parent_cate_no == 1 이 최상위 분류다.
    """
    with create_client() as client:
        response = client.get(
            f"{base_url.rstrip('/')}/exec/front/Product/SubCategory"
        )
        response.raise_for_status()
        return response.json()
