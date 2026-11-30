
from crawlers.fishermanbt import crawl_fishermanbt


def main():

    print("=" * 70)
    print("피셔맨브라더스 크롤링 테스트")
    print("=" * 70)

    products = crawl_fishermanbt()

    print("\n" + "=" * 70)
    print(f"최종 크롤링 상품 수: {len(products)}개")
    print("=" * 70)

    # 상품 10개 출력
    print("\n[상품 샘플]")

    for i, product in enumerate(products[:10], start=1):

        print(f"\n--- 상품 {i} ---")
        print(f"상품명   : {product['name']}")
        print(f"판매상태 : {product['status']}")
        print(f"가격     : {product['price']}")
        print(f"상품 URL : {product['product_url']}")
        print(f"이미지   : {product['image_url']}")

    # 누락 데이터 확인
    print("\n" + "=" * 70)
    print("데이터 검증")
    print("=" * 70)

    missing_name = 0
    missing_price = 0
    missing_url = 0
    missing_image = 0

    for product in products:

        if not product["name"]:
            missing_name += 1

        if product["price"] is None:
            missing_price += 1

        if not product["product_url"]:
            missing_url += 1

        if not product["image_url"]:
            missing_image += 1

    print(f"상품명 없음 : {missing_name}개")
    print(f"가격 없음   : {missing_price}개")
    print(f"URL 없음    : {missing_url}개")
    print(f"이미지 없음 : {missing_image}개")

    print("\n" + "=" * 70)
    print("테스트 완료")
    print("=" * 70)


if __name__ == "__main__":
    main()

