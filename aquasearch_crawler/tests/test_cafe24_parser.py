"""
Cafe24 공통 크롤러 테스트 (네트워크 없이 저장된 HTML로 검사)

실행:
    python -m unittest tests.test_cafe24_parser
"""

import unittest
from pathlib import Path
from unittest import mock

from platforms import cafe24
from sites import SITES


FIXTURES = Path(__file__).parent / "fixtures" / "cafe24"


def parse_fixture(filename, site_key):
    html = (FIXTURES / filename).read_text(encoding="utf-8")
    return cafe24.parse_list_page(html, SITES[site_key])


class HelperTest(unittest.TestCase):

    def test_canonical_product_url_keeps_only_product_no(self):
        self.assertEqual(
            cafe24.canonical_product_url("https://healingaqua.co.kr/", "4750"),
            "https://healingaqua.co.kr/product/detail.html?product_no=4750",
        )

    def test_parse_number(self):
        self.assertEqual(cafe24.parse_number("19,000 won"), 19000)
        self.assertEqual(cafe24.parse_number("8,000원 (2,000원 할인)"), 8000)
        self.assertIsNone(cafe24.parse_number("문의"))
        self.assertIsNone(cafe24.parse_number(None))


class ParseListPageTest(unittest.TestCase):

    def test_every_product_has_required_fields(self):
        cases = [
            ("alphafish_soldout.html", "alphafish"),
            ("healingaqua_soldout.html", "healingaqua"),
            ("aquavillage.html", "aquavillage"),
            ("sangaqua.html", "sangaqua"),
            ("chunjane.html", "chunjane"),
        ]

        for filename, site_key in cases:
            with self.subTest(filename):
                products = parse_fixture(filename, site_key)

                self.assertGreater(len(products), 0)

                for product in products.values():
                    self.assertTrue(product["name"])
                    self.assertNotIn("상품명", product["name"])
                    self.assertIsInstance(product["price"], int)
                    self.assertTrue(product["image_url"].startswith("https://"))
                    self.assertRegex(
                        product["product_url"],
                        r"^https://[^/]+/product/detail\.html\?product_no=\d+$",
                    )

    def test_pretty_url_is_canonicalized(self):
        products = parse_fixture("chunjane.html", "chunjane")

        self.assertEqual(
            products["1231"]["product_url"],
            "https://chunjane.com/product/detail.html?product_no=1231",
        )

    def test_sold_out_icon(self):
        for filename, site_key in [
            ("alphafish_soldout.html", "alphafish"),
            ("healingaqua_soldout.html", "healingaqua"),
        ]:
            with self.subTest(filename):
                products = parse_fixture(filename, site_key)
                statuses = {p["status"] for p in products.values()}

                self.assertEqual(statuses, {"sold_out"})

    def test_on_sale_page_has_no_sold_out(self):
        products = parse_fixture("aquavillage.html", "aquavillage")
        statuses = {p["status"] for p in products.values()}

        self.assertEqual(statuses, {"on_sale"})

    def test_sale_price_wins_over_consumer_price(self):
        # 소비자가 12,000원 / 판매가 8,000원
        products = parse_fixture("healingaqua_soldout.html", "healingaqua")
        self.assertEqual(products["492"]["price"], 8000)

        # ec-data-custom=14900 (소비자가) / ec-data-price=9900
        products = parse_fixture("aquavillage.html", "aquavillage")
        self.assertEqual(products["2101"]["price"], 9900)

    def test_price_inquiry_is_none(self):
        products = parse_fixture("healingaqua_inquiry.html", "healingaqua")
        self.assertIsNone(products["4396"]["price"])

    def test_recommended_block_does_not_duplicate(self):
        # 추천 상품 영역과 본 목록에 같은 상품이 함께 나오는 페이지
        products = parse_fixture("sangaqua.html", "sangaqua")
        self.assertEqual(len(products), len(set(products)))


class CrawlCategoryTest(unittest.TestCase):

    def make_page(self, numbers):
        items = "".join(
            f'<li id="anchorBoxId_{no}">'
            f'<div class="description" ec-data-price="1000">'
            f'<p class="name"><a href="/product/x/{no}/">상품{no}</a></p></div>'
            f'<img id="eListPrdImage{no}_1" src="//img.test/{no}.jpg"></li>'
            for no in numbers
        )
        return f"<ul>{items}</ul>"

    def crawl(self, pages):
        site = {"name": "test", "base_url": "https://shop.test"}
        category = {"name": "생물", "cate_no": 1, "category": ["생물"]}
        products = {}

        responses = [self.make_page(numbers) for numbers in pages]

        with mock.patch.object(cafe24, "fetch", side_effect=responses) as fetch:
            cafe24.crawl_category(None, site, category, products)

        return products, fetch.call_count

    def test_categories_attached(self):
        products, _ = self.crawl([[1, 2], []])

        self.assertEqual(products["1"]["categories"], ["생물"])

    def test_categories_merged_across_shop_categories(self):
        # 같은 상품이 두 분류에 있으면 두 분류의 category 를 합친다
        site = {"name": "test", "base_url": "https://shop.test"}
        products = {}
        responses = [self.make_page([1, 2]), self.make_page([]), self.make_page([2, 3]), self.make_page([])]

        with mock.patch.object(cafe24, "fetch", side_effect=responses):
            cafe24.crawl_category(None, site, {"name": "a", "cate_no": 1, "category": ["생물"]}, products)
            cafe24.crawl_category(None, site, {"name": "b", "cate_no": 2, "category": ["약품", "청소"]}, products)

        self.assertEqual(products["1"]["categories"], ["생물"])
        self.assertEqual(products["2"]["categories"], ["생물", "약품", "청소"])
        self.assertEqual(products["3"]["categories"], ["약품", "청소"])

    def test_stops_on_empty_page(self):
        products, calls = self.crawl([[1, 2], [3], []])

        self.assertEqual(sorted(products), ["1", "2", "3"])
        self.assertEqual(calls, 3)

    def test_stops_when_page_repeats(self):
        # 범위를 넘으면 마지막 페이지(또는 추천 영역)만 반복되는 경우
        products, calls = self.crawl([[1, 2], [3, 1], [3, 1]])

        self.assertEqual(sorted(products), ["1", "2", "3"])
        self.assertEqual(calls, 3)


if __name__ == "__main__":
    unittest.main()
