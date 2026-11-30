from crawlers.raraaqua import crawl_raraaqua
from urllib.parse import urlparse


def test_raraaqua():

    # 1. 크롤링 실행
    products = crawl_raraaqua()

    print("\n========== 크롤링 결과 ==========")

    print(f"총 수집 상품: {len(products)}개")

    # 2. 검증
    errors = []
    warnings = []

    for i, product in enumerate(products, start=1):

        name = product["name"]
        status = product["status"]
        price = product["price"]
        product_url = product["product_url"]
        image_url = product["image_url"]

        # 이름 검증
        if not name:
            errors.append(f"{i}: 상품명 없음")

        # 판매 상태 검증
        if status not in ["on_sale", "sold_out"]:
            errors.append(f"{i}: 잘못된 판매 상태")

        # 가격 검증
        if price is None or price == "":
            warnings.append(f"{i}: 가격 없음")

        elif not str(price).isdigit():
            errors.append(f"{i}: 잘못된 가격 {price}")

        # 상품 URL 검증
        if not product_url:
            errors.append(f"{i}: 상품 URL 없음")

        elif urlparse(product_url).netloc not in [
            "raraaqua.com",
            "www.raraaqua.com"
        ]:
            errors.append(f"{i}: 잘못된 상품 URL")

        # 이미지 URL 검증
        if not image_url:
            errors.append(f"{i}: 이미지 URL 없음")

        elif not image_url.startswith(("http://", "https://")):
            errors.append(f"{i}: 잘못된 이미지 URL")

    # 3. 중복 확인
    urls = [p["product_url"] for p in products]

    duplicate_count = len(urls) - len(set(urls))

    # 4. 판매 상태 집계
    on_sale_count = sum(
        1 for p in products
        if p["status"] == "on_sale"
    )

    sold_out_count = sum(
        1 for p in products
        if p["status"] == "sold_out"
    )

    # 5. 전체 결과 출력
    print("\n========== 검증 결과 ==========")

    print(f"수집 상품: {len(products)}개")
    print(f"판매중: {on_sale_count}개")
    print(f"품절: {sold_out_count}개")
    print(f"중복 상품: {duplicate_count}개")
    print(f"오류: {len(errors)}개")
    print(f"경고: {len(warnings)}개")

    # 6. 오류 출력
    if errors:
        print("\n[오류 목록]")

        for error in errors:
            print(error)

    # 7. 경고 출력
    if warnings:
        print("\n[경고 목록]")

        for warning in warnings:
            print(warning)

    # 8. 전체 상품 출력
    print("\n========== 전체 상품 목록 ==========")

    for i, product in enumerate(products, start=1):
        print(
            f"{i}. [{product['status']}] "
            f"{product['name']} / "
            f"{product['price']}원"
        )

    # 9. 상품 수 확인
    print("\n========== 최종 확인 ==========")

    expected_count = 189

    if len(products) == expected_count:
        print("예상 상품 수와 일치합니다.")
    else:
        print(
            f"예상 상품 수와 다릅니다. "
            f"예상: {expected_count}, "
            f"실제: {len(products)}"
        )

    if not errors and duplicate_count == 0:
        print("데이터 형식 검증 통과")
    else:
        print("데이터 검증 실패")


if __name__ == "__main__":
    test_raraaqua()