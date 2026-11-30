import json

from playwright.sync_api import sync_playwright


BASE_URL = "https://www.medifish.store/"
CATEGORY_URL = f"{BASE_URL}/fish"
MAX_PAGE = 21


def crawl_medifish():
    products = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for page_number in range(1, MAX_PAGE + 1):

            if page_number == 1:
                url = CATEGORY_URL
            else:
                #https://www.medifish.store/fish/?&page=2&sort=recent
                url = f"{CATEGORY_URL}/?&page={page_number}&sort=recent"

            print(f"\n[{page_number}페이지] 접속: {url}")

            page.goto(url, wait_until="domcontentloaded")

            items = page.locator(".shop-item._shop_item")

            print(f"[{page_number}페이지] 발견 상품: {items.count()}개")

            for i in range(items.count()):

                item = items.nth(i)

                # 1. 상품 기본 데이터
                data = item.get_attribute("data-product-properties")

                if not data:
                    print(f"  - 상품 데이터 없음: {i}")
                    continue

                try:
                    raw_product = json.loads(data)

                except json.JSONDecodeError:
                    print(f"  - JSON 파싱 실패: {i}")
                    continue
                
                # 2. 중복 제거용 ID
                idx = raw_product.get("idx")

                if idx is None:
                    print(f"  - idx 없음: {i}")
                    continue

                # 3. 상품 URL
                href = item.locator("a").first.get_attribute("href")

                if href:
                    product_url = BASE_URL + href
                else:
                    product_url = None

                # 4. 판매 여부
                sold_out = item.locator(".prod_icon.sold_out")

                if sold_out.count() > 0:
                    status = "sold_out"
                else:
                    status = "on_sale"

                # 5. 크롤링 결과
                product = {
                    "name": raw_product.get("name"),
                    "status": status,
                    "price": raw_product.get("price"),
                    "product_url": product_url,
                    "image_url": raw_product.get("image_url"),
                }
                
                products[idx] = product


        browser.close()

    return list(products.values())