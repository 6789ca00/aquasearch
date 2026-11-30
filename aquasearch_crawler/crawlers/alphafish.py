from playwright.sync_api import sync_playwright
from urllib.parse import urljoin


BASE_URL = "https://alphafish.co.kr"

CATEGORIES = [
    {
        "name": "열대어",
        "url": f"{BASE_URL}/category/열대어/82/",
        "max_page": 15,
    },
    {
        "name": "새우/가재",
        "url": f"{BASE_URL}/category/새우가재/43/",
        "max_page": 2,
    },
    {
        "name": "해수어",
        "url": f"{BASE_URL}/category/해수어/115/",
        "max_page": 1,
    },
        {
        "name": "달팽이/양서류/파충류",
        "url": f"{BASE_URL}/category/달팽이양서류파충류/54/",
        "max_page": 1,
    },
]


def crawl_alphafish():
    products = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for category in CATEGORIES:
            category_name = category["name"]
            category_url = category["url"]
            max_page = category["max_page"]

            print(f"\n===== {category_name} =====")

            for page_number in range(1, max_page + 1):
                url = f"{category_url}?page={page_number}"

                print(f"\n[{page_number}페이지] 접속: {url}")

                page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                items = page.locator('li[id^="anchorBoxId_"]')

                item_count = items.count()

                print(
                    f"[{page_number}페이지] "
                    f"발견 상품: {item_count}개"
                )

                if item_count == 0:
                    print("상품이 없어 다음 카테고리로 이동합니다.")
                    break

                for i in range(item_count):
                    item = items.nth(i)

                    # 1. 이름
                    name = item.locator(
                        ".description .name a"
                    ).inner_text()

                    # 2. 판매 여부
                    sold_out = item.locator('img[alt="품절"]')

                    if sold_out.count() > 0:
                        status = "sold_out"
                    else:
                        status = "on_sale"

                    # 3. 가격
                    price = item.locator(
                        ".description"
                    ).get_attribute("ec-data-price")

                    if not price:
                        price = None
                        print(f"  - 가격 없음: {i}번째 상품")

                    # 4. 상품 URL
                    href = item.locator(
                        ".description .name a"
                    ).get_attribute("href")

                    product_url = (
                        urljoin(BASE_URL, href)
                        if href else None
                    )

                    # 5. 이미지 URL
                    image_url = item.locator(
                        'img[id^="eListPrdImage"]'
                    ).get_attribute("src")

                    if image_url:
                        image_url = urljoin(BASE_URL, image_url)

                    # 6. 크롤링 결과
                    product = {
                        "name": name.strip(),
                        "status": status,
                        "price": price,
                        "product_url": product_url,
                        "image_url": image_url,
                    }

                    if product_url:
                        products[product_url] = product

            print(
                f"\n[{category_name}] "
                f"수집 완료: {len(products)}개"
            )

        browser.close()

    return list(products.values())