from playwright.sync_api import sync_playwright
from urllib.parse import urljoin


BASE_URL = "https://raraaqua.com"

CATEGORIES = [
    {
        "name": "생물",
        "url": f"{BASE_URL}/category/생물-N/575/",
    },
]


def crawl_raraaqua():
    products = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page(
            viewport={"width": 1280, "height": 900}
        )

        for category in CATEGORIES:
            category_name = category["name"]
            category_url = category["url"]

            print(f"\n===== {category_name} =====")

            page.goto(
                category_url,
                wait_until="domcontentloaded"
            )

            selector = 'li[id^="anchorBoxId_"]'

            page.locator(selector).first.wait_for(
                state="attached",
                timeout=15000
            )

            previous_count = 0
            no_change_count = 0
            scroll_count = 0

            while True:
                items = page.locator(selector)
                item_count = items.count()

                # 1. 새롭게 추가된 상품만 추출
                if item_count > previous_count:

                    print(
                        f"\n상품 증가: {previous_count} → {item_count}"
                    )

                    for i in range(previous_count, item_count):
                        item = items.nth(i)

                        # 이름
                        name = item.locator(
                            ".description .name a"
                        ).inner_text()

                        # 판매 여부
                        sold_out = item.locator(
                            'img[alt="품절"]'
                        )

                        status = (
                            "sold_out"
                            if sold_out.count() > 0
                            else "on_sale"
                        )

                        # 가격
                        price = item.locator(
                            ".description"
                        ).get_attribute("ec-data-price")

                        # 상품 URL
                        href = item.locator(
                            ".description .name a"
                        ).get_attribute("href")

                        product_url = (
                            urljoin(BASE_URL, href)
                            if href else None
                        )

                        # 이미지 URL
                        image_url = item.locator(
                            'img[id^="eListPrdImage"]'
                        ).get_attribute("src")

                        if image_url:
                            image_url = urljoin(BASE_URL, image_url)

                        # 상품 데이터
                        product = {
                            "name": name.strip(),
                            "status": status,
                            "price": price,
                            "product_url": product_url,
                            "image_url": image_url,
                        }

                        if product_url:
                            products[product_url] = product

                    previous_count = item_count
                    no_change_count = 0

                else:
                    no_change_count += 1

                # 2. 현재 스크롤 위치 확인
                scroll_info = page.evaluate(
                    """() => ({
                        position: window.scrollY,
                        height: document.documentElement.scrollHeight,
                        viewport: window.innerHeight
                    })"""
                )

                is_bottom = (
                    scroll_info["position"]
                    + scroll_info["viewport"]
                    >= scroll_info["height"] - 10
                )

                # 3. 종료 조건
                if is_bottom and no_change_count >= 5:
                    print("\n페이지 하단에서 상품 증가 없음")
                    print("크롤링 종료")
                    break

                # 비정상적인 무한 반복 방지
                if scroll_count >= 300:
                    print("\n최대 스크롤 횟수 도달")
                    print("수집 누락 여부 확인 필요")
                    break

                # 4. 마우스 휠로 스크롤
                page.mouse.wheel(0, 1500)

                scroll_count += 1

                # 5. 상품 로딩 대기
                page.wait_for_timeout(700)

                print(
                    f"[스크롤 {scroll_count}] "
                    f"현재 상품: {item_count}개 / "
                    f"수집 완료: {len(products)}개"
                )

            print(
                f"\n[{category_name}] 수집 완료: "
                f"{len(products)}개"
            )

        browser.close()

    return list(products.values())