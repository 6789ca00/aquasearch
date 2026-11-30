from crawlers.damaqua import crawl_damaqua
from urllib.parse import urlparse


def test_damaqua():
    products = crawl_damaqua()

    print("\n========== 크롤링 결과 ==========")
    print(f"총 수집 상품: {len(products)}개")

    errors = []
    warnings = []

    for i, product in enumerate(products, start=1):
        name = product["name"]
        status = product["status"]
        price = product["price"]
        product_url = product["product_url"]
        image_url = product["image_url"]

        if not name:
            errors.append(f"{i}: 상품명 없음")

        if status not in ["on_sale", "sold_out"]:
            errors.append(f"{i}: 잘못된 판매 상태")

        if price is None or price == "":
            warnings.append(f"{i}: 가격 없음")
        elif not str(price).isdigit():
            errors.append(f"{i}: 잘못된 가격 {price}")

        if not product_url:
            errors.append(f"{i}: 상품 URL 없음")
        elif urlparse(product_url).netloc not in [
            "damaqua.com", "www.damaqua.com"
        ]:
            errors.append(f"{i}: 잘못된 상품 URL")

        if not image_url:
            errors.append(f"{i}: 이미지 URL 없음")
        elif not image_url.startswith(("http://", "https://")):
            errors.append(f"{i}: 잘못된 이미지 URL")

    urls = [p["product_url"] for p in products]
    duplicate_count = len(urls) - len(set(urls))

    on_sale_count = sum(
        1 for p in products if p["status"] == "on_sale"
    )

    sold_out_count = sum(
        1 for p in products if p["status"] == "sold_out"
    )

    print("\n========== 검증 결과 ==========")
    print(f"수집 상품: {len(products)}개")
    print(f"판매중: {on_sale_count}개")
    print(f"품절: {sold_out_count}개")
    print(f"중복 상품: {duplicate_count}개")
    print(f"오류: {len(errors)}개")
    print(f"경고: {len(warnings)}개")

    if errors:
        print("\n[오류 목록]")
        for error in errors:
            print(error)

    if warnings:
        print("\n[경고 목록]")
        for warning in warnings:
            print(warning)

    print("\n========== 전체 상품 목록 ==========")

    for i, product in enumerate(products, start=1):
        print(
            f"{i}. [{product['status']}] "
            f"{product['name']} / {product['price']}원"
        )

    print("\n========== 최종 확인 ==========")

    if errors or duplicate_count:
        print("데이터 형식 검증 실패")
    else:
        print("데이터 형식 검증 통과")

    print("참고: 웹페이지에 표시된 전체 상품 수는 222개였습니다.")
    print("실제 수집 수와 비교해 누락 여부를 확인하세요.")


if __name__ == "__main__":
    test_damaqua()