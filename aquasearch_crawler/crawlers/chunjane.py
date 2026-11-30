from playwright.sync_api import sync_playwright

BASE_URL = "https://chunjane.com"

CATEGORIES = [
    {
        "name": "열대어",
        "url": f"{BASE_URL}/category/열대어/432/",
        "max_page": 4,
    },
    {
        "name": "구피",
        "url": f"{BASE_URL}/category/구피/279/",
        "max_page": 2,
    },
    {
        "name": "기타",
        "url": f"{BASE_URL}/category/기타/286/",
        "max_page": 1,
    },
    {
        "name": "새우",
        "url": f"{BASE_URL}/category/새우/116/",
        "max_page": 1,
    },      
]


def crawl_chunjane():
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

                page.goto(url, wait_until="domcontentloaded")

                items = page.locator('li[id^="anchorBoxId_"]')

                print(f"[{page_number}페이지] 발견 상품: {items.count()}개")

                if items.count() == 0:
                    print("상품이 없어 다음 카테고리로 이동합니다.")
                    break

                for i in range(items.count()):
                    item = items.nth(i)

                    # 1. 이름
                    name = item.locator(".description .name a").inner_text()

                    # 2. 판매 여부
                    sold_out = item.locator('img[alt="품절"]')

                    if sold_out.count() > 0:
                        status = "sold_out"
                    else:
                        status = "on_sale"

                    # 3. 가격
                    price_locator = item.locator(".spec > li").first.locator("span")

                    if price_locator.count() > 1:
                        price = price_locator.nth(1).inner_text()
                    else:
                        price = None
                        print(f"  - 가격 없음: {i}번째 상품")

                    # 4. 상품 URL
                    href = item.locator(".description .name a").get_attribute("href")

                    if href:
                        product_url = BASE_URL + href
                    else:
                        product_url = None

                    # 5. 이미지 URL
                    image_url = item.locator(
                        'img[id^="eListPrdImage"]'
                    ).get_attribute("src")

                    if image_url and image_url.startswith("//"):
                        image_url = "https:" + image_url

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

        browser.close()

    return list(products.values())