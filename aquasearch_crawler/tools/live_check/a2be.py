from playwright.sync_api import sync_playwright


BASE_URL = "https://a2be.net"
CATEGORY_URL = f"{BASE_URL}/product/list.html?cate_no=748"

MAX_PAGE = 25


def crawl_a2be():

    products = {}

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)

        page = browser.new_page()

        for page_number in range(1, MAX_PAGE + 1):

            url = f"{CATEGORY_URL}&page={page_number}"

            print(f"\n[{page_number}페이지] 접속: {url}")

            page.goto(url, wait_until="domcontentloaded")

            items = page.locator(".df-prl-item")

            print(f"[{page_number}페이지] 발견 상품: {items.count()}개")

            for i in range(items.count()):

                item = items.nth(i)

                # 1. 이름
                name = item.locator(".df-prl-name").inner_text()

                # 2. 판매 여부
                sold_out = item.locator('img[alt="품절"]')

                if sold_out.count() > 0:
                    status = "sold_out"
                else:
                    status = "on_sale"

                # 3. 가격
                price_locator = item.locator(".product_price")

                if price_locator.count() == 0:
                    print(f"  - 가격 없음: {i}번째 상품")
                    print(f"  - 이름: {name}")
                    continue

                price_text = price_locator.inner_text()

                price = int(
                    price_text
                    .replace(",", "")
                    .replace("won", "")
                    .strip()
                )

                # 4. 상품 URL
                href = item.locator(".df-prl-name").get_attribute("href")

                if href:
                    product_url = BASE_URL + href
                else:
                    product_url = None

                # 5. 이미지 URL
                image = item.locator("img.thumb")

                if image.count() > 0:
                    image_url = image.get_attribute("src")

                    if image_url and image_url.startswith("//"):
                        image_url = "https:" + image_url
                else:
                    image_url = None

                # 6. 크롤링 결과
                product = {
                    "name": name,
                    "status": status,
                    "price": price,
                    "product_url": product_url,
                    "image_url": image_url,
                }

                # 상품 URL 기준 중복 제거
                products[product_url] = product

        browser.close()

    return list(products.values())


if __name__ == "__main__":

    products = crawl_a2be()

    print(f"\n총 상품 수: {len(products)}개")

    for product in products[:5]:
        print(product)