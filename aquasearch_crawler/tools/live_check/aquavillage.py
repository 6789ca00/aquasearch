from crawlers.aquavillage import crawl_aquavillage


def main():
    products = crawl_aquavillage()

    print("\n" + "=" * 60)
    print(f"총 상품 수: {len(products)}")
    print("=" * 60)

    for product in products[:10]:
        print(product)


if __name__ == "__main__":
    main()