"""
플랫폼 크롤러 공통 부품

각 플랫폼 모듈은
    category_page_url(site, category, page_number) -> url
    parse_list_page(html, site, page_url)          -> {상품키: product}
만 구현하고, 페이지 순회는 crawl_site 가 맡는다.
"""

import re
import time
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup


USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0 Safari/537.36"
)

REQUEST_DELAY = 0.5     # 요청 간 대기 (초)
MAX_RETRIES = 3
MAX_PAGES = 300         # 카테고리당 안전 상한

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
# "15000원" / "1만5천원" / "2만원" — "1쌍 15000원" 의 수량(1)을 가격으로 읽지 않도록
WON_AMOUNT = re.compile(r"(?:(\d[\d,]*)\s*만\s*)?(?:(\d)\s*천\s*)?(\d[\d,]*)?\s*원")
SOLD_OUT_TEXT = re.compile(r"sold_?out|soldout|품절", re.I)
PRICE_SELECTOR = '[class*="price"], [id*="price"], [class*="cost"]'
WON_TEXT = re.compile(r"\d.*원|￦\s*\d")
CONTAINER_TAGS = ("li", "td", "dl")
GENERIC_ALTS = {"상품 섬네일", "상품이미지", "기획전 이미지"}
# "가격 문의" 상품에 1111111111 같은 값을 넣어두는 몰이 있다
MAX_PRICE = 100_000_000


# ============================================================
# 1. HTTP
# ============================================================

def create_client():
    return httpx.Client(
        headers={"User-Agent": USER_AGENT},
        timeout=20,
        follow_redirects=True,
    )


def fetch(client, url, encoding=None):
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = client.get(url)
            response.raise_for_status()
            time.sleep(REQUEST_DELAY)

            if encoding:
                return response.content.decode(encoding, errors="replace")

            return response.text

        except httpx.HTTPError as error:
            last_error = error
            print(f"  - 요청 실패 ({attempt}/{MAX_RETRIES}): {url} / {error}")
            time.sleep(REQUEST_DELAY * attempt * 2)

    raise last_error


# ============================================================
# 2. 파싱 도우미
# ============================================================

def parse_number(text):
    """'12,000원' → 12000 / '1쌍 1만5천원' → 15000 / '7500.00' → 7500"""
    if not text:
        return None

    won = parse_won(str(text))

    if won is not None:
        return won

    match = NUMBER.search(str(text))

    if not match:
        return None

    return int(float(match.group().replace(",", "")))


def parse_won(text):
    """'원' 이 붙은 첫 금액. 만/천 단위도 읽는다"""
    for match in WON_AMOUNT.finditer(text):
        man, cheon, rest = (
            int(group.replace(",", "")) if group else 0
            for group in match.groups()
        )

        if any(match.groups()):
            return man * 10000 + cheon * 1000 + rest

    return None


def clean_text(text):
    return re.sub(r"\s+", " ", text or "").strip()


def is_struck(element):
    """취소선(정가) 표시인지"""
    for node in [element, *element.parents]:
        if node.name in ("s", "del", "strike"):
            return True

        if "line-through" in (node.get("style") or ""):
            return True

    return False


def last_price(elements):
    """선택된 요소들 안에서 취소선이 아닌 마지막 금액"""
    price = None

    for element in elements:
        for text_node in element.find_all(string=NUMBER):
            if "적립" in text_node or "%" in text_node:
                continue

            if not is_struck(text_node.parent):
                price = parse_number(text_node) or price

    return price


def image_src(image):
    if not image:
        return None

    for attribute in ("data-original", "ec-data-src", "data-src", "src"):
        src = image.get(attribute)

        if src and not src.startswith("data:"):
            return src

    return None


# ============================================================
# 3. 링크 기반 목록 파싱 (고도몰 / 메이크샵 / 영카트)
#
# 상품 상세 링크를 찾고, 그 링크를 감싸는 목록 칸(li/td/dl)에서
# 이름·가격·품절·이미지를 읽는다.
# ============================================================

def item_container(link):
    """상품 링크를 감싸면서 이미지를 포함하는 가장 가까운 목록 칸"""
    fallback = None

    for node in link.parents:
        if node.name in CONTAINER_TAGS:
            fallback = fallback or node

            if node.find("img"):
                return node

    return fallback or link.parent


def parse_item_name(item, product_key, link_pattern):
    names = []

    for link in item.find_all("a", href=link_pattern):
        if link_pattern.search(link["href"]).group(1) != product_key:
            continue

        text = clean_text(link.get_text(" "))

        if text:
            names.append(text)

    element = item.select_one('[class*="name"]')

    if element:
        names.append(clean_text(element.get_text(" ")))

    names = [name for name in names if name]

    if names:
        return max(names, key=len)

    image = item.find("img", alt=True)

    if image and image["alt"].strip() and image["alt"].strip() not in GENERIC_ALTS:
        return image["alt"].strip()

    # 마지막 수단: 칸 안의 첫 글줄 중 금액/순위 표시가 아닌 것
    for text in item.stripped_strings:
        if len(text) > 3 and not WON_TEXT.search(text) and not NUMBER.fullmatch(text):
            return clean_text(text)

    return None


def parse_item_price(item):
    price = find_item_price(item)

    if price is not None and price >= MAX_PRICE:
        return None

    return price


def find_item_price(item):
    # 1) 고도몰5 장바구니/찜 버튼의 실제 판매가
    element = item.select_one("[data-goods-price]")

    if element:
        price = parse_number(element["data-goods-price"])

        if price:
            return price

    # 2) 가격 영역에서 취소선이 아닌 마지막 금액
    price = last_price(item.select(PRICE_SELECTOR))

    if price is not None:
        return price

    # 3) 구형 스킨: "원" / "￦" 이 붙은 금액
    for text_node in item.find_all(string=WON_TEXT):
        if "적립" not in text_node and not is_struck(text_node.parent):
            price = parse_number(text_node)

    return price


def parse_item_sold_out(item, sold_out_selector=None):
    if item.select_one('[class*="soldout"], [class*="sold_out"]'):
        return True

    # 품절 표시가 이름·alt 없는 이미지인 몰 (예: 그린피쉬 ic_no.gif)
    if sold_out_selector and item.select_one(sold_out_selector):
        return True

    for image in item.find_all("img"):
        if SOLD_OUT_TEXT.search(image.get("src") or "") or "품절" in (image.get("alt") or ""):
            return True

    return False


def parse_item_image(item, page_url, link_pattern):
    link = item.find("a", href=link_pattern)
    image = link.find("img") if link else None
    src = image_src(image or item.find("img"))

    return urljoin(page_url, src) if src else None


def parse_linked_products(html, page_url, link_pattern, make_product_url, sold_out_selector=None):
    """
    link_pattern: 상품 상세 링크 정규식. group(1) 이 상품 번호
    make_product_url: 상품 번호 → 정규화된 상품 URL
    sold_out_selector: 기본 품절 판정 외에 추가로 볼 CSS 선택자 (사이트 설정)
    """
    soup = BeautifulSoup(html, "html.parser")
    products = {}

    for link in soup.find_all("a", href=link_pattern):
        key = link_pattern.search(link["href"]).group(1)

        if key in products:
            continue

        item = item_container(link)
        name = parse_item_name(item, key, link_pattern)

        # 배너 등 상품명이 없는 링크는 건너뛴다
        if not name:
            continue

        products[key] = {
            "name": name,
            "status": "sold_out" if parse_item_sold_out(item, sold_out_selector) else "on_sale",
            "price": parse_item_price(item),
            "product_url": make_product_url(key),
            "image_url": parse_item_image(item, page_url, link_pattern),
        }

    return products


# ============================================================
# 4. 크롤링
# ============================================================

def upgrade_image_urls(products, site):
    """
    https_images: 페이지는 http 로만 열리지만 이미지는 https 로도 나오는 몰.
    http 이미지는 https 사이트에서 mixed content 로 막힐 수 있다.
    """
    if not site.get("https_images"):
        return products

    for product in products.values():
        image_url = product.get("image_url")

        if image_url and image_url.startswith("http://"):
            product["image_url"] = "https://" + image_url[len("http://"):]

    return products


def add_page_products(products, page_products, category):
    """
    한 페이지 상품을 누적 목록에 넣고 새로 들어간 상품 키를 돌려준다.
    이미 다른 분류에서 나온 상품은 이 분류의 category 를 합친다.
    """
    new_keys = []

    for key, product in page_products.items():
        if key not in products:
            products[key] = {**product, "categories": []}
            new_keys.append(key)

        for name in category["category"]:
            if name not in products[key]["categories"]:
                products[key]["categories"].append(name)

    return new_keys


def crawl_category(client, site, category, products, page_url, parse_page):
    """
    페이지를 1부터 넘기다가 상품이 없거나 새 상품이 없으면 멈춘다.
    """
    added = 0

    for page_number in range(1, MAX_PAGES + 1):
        url = page_url(site, category, page_number)
        html = fetch(client, url, site.get("encoding"))
        page_products = upgrade_image_urls(parse_page(html, site, url), site)

        new_keys = add_page_products(products, page_products, category)

        print(
            f"  [{category['name']} {page_number}p] "
            f"상품 {len(page_products)}개 / 신규 {len(new_keys)}개"
        )

        if not new_keys:
            break

        added += len(new_keys)

    return added


def crawl_site(site, page_url, parse_page):
    products = {}
    failed = []

    with create_client() as client:
        for category in site["categories"]:
            print(f"\n===== {category['name']} =====")

            try:
                added = crawl_category(client, site, category, products, page_url, parse_page)
                print(f"[{category['name']}] 신규 {added}개 / 누적 {len(products)}개")

            except Exception as error:
                failed.append(category["name"])
                print(f"[{category['name']}] 실패: {error}")

    if failed:
        print(f"\n실패한 카테고리: {', '.join(failed)}")

        if len(failed) == len(site["categories"]):
            raise RuntimeError(f"{site['name']}: 모든 카테고리 수집 실패")

    return list(products.values())
