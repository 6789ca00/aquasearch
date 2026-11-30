from playwright.sync_api import sync_playwright


BASE_URL = "https://aquavillage.co.kr"

CATEGORIES = [
    {
        "name": "매장생물",
        "url": f"{BASE_URL}/category/매장생물/23/",
        "max_page": 43,
    },
]


def crawl_aquavillage():
    products = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for category in CATEGORIES:
            category_name = category["name"]
            category_url = category["url"]
            max_page = category["max_page"]

            print(f"\n===== {category_name} =====")

            # 1. 카테고리 접속
            print(f"\n접속: {category_url}")

            page.goto(
                category_url,
                wait_until="domcontentloaded"
            )

            # 2. 상품 더보기
            for page_number in range(1, max_page + 1):
                items = page.locator(
                    'li[id^="anchorBoxId_"]'
                )

                current_page = page.locator(
                    "#more_current_page"
                )

                total_page = page.locator(
                    "#more_total_page"
                )

                if (
                    current_page.count() > 0
                    and total_page.count() > 0
                ):
                    current = current_page.inner_text()
                    total = total_page.inner_text()

                    print(
                        f"[{current}/{total}] "
                        f"현재 상품: {items.count()}개"
                    )
                else:
                    print(
                        f"[{page_number}회] "
                        f"현재 상품: {items.count()}개"
                    )

                more_button = page.locator(
                    "a.btnMore"
                )

                if more_button.count() == 0:
                    print("더보기 버튼이 없어 종료합니다.")
                    break

                if not more_button.is_visible():
                    print("더보기 버튼이 보이지 않아 종료합니다.")
                    break

                more_button.click()

                page.wait_for_timeout(1000)

            # 3. 최종 상품 수
            items = page.locator(
                'li[id^="anchorBoxId_"]'
            )

            print(f"\n최종 상품 수: {items.count()}개")

            # 4. 상품 정보 수집
            for i in range(items.count()):
                item = items.nth(i)

                # 1. 이름
                name_locator = item.locator(
                    ".description .name a"
                )

                if name_locator.count() > 0:
                    name = name_locator.first.inner_text().strip()
                else:
                    name = None
                    print(f"  - 이름 없음: {i}번째 상품")

                # 2. 판매 여부
                sold_out = item.locator(
                    'img[alt="품절"]'
                )

                if sold_out.count() > 0:
                    status = "sold_out"
                else:
                    status = "on_sale"

                # 3. 가격
                price_locator = item.locator(
                    '.spec > li:has(strong:has-text("판매가")) > span'
                )

                if price_locator.count() > 0:
                    price = price_locator.first.inner_text().strip()
                else:
                    price = None
                    print(f"  - 가격 없음: {i}번째 상품")

                # 4. 상품 URL
                if name_locator.count() > 0:
                    href = name_locator.first.get_attribute("href")

                    if href:
                        product_url = BASE_URL + href
                    else:
                        product_url = None
                else:
                    product_url = None
                    print(f"  - 상품 URL 없음: {i}번째 상품")

                # 5. 이미지 URL
                image_locator = item.locator(
                    'img[id^="eListPrdImage"]'
                )

                if image_locator.count() > 0:
                    image_url = image_locator.first.get_attribute(
                        "src"
                    )

                    if (
                        image_url
                        and image_url.startswith("//")
                    ):
                        image_url = "https:" + image_url
                else:
                    image_url = None
                    print(f"  - 이미지 없음: {i}번째 상품")

                # 6. 크롤링 결과
                product = {
                    "name": name,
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