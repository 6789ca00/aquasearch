"""
고도몰 / 아임웹 / 메이크샵 / 영카트 / 두리안 / 몬스터하우스 크롤러 + Cafe24 구형 스킨 테스트
(네트워크 없이 저장된 HTML로 검사)

실행:
    python -m unittest tests.test_platform_parsers
"""

import unittest
from pathlib import Path

from platforms import base, cafe24, durian, godomall, imweb, makeshop, monsterhouse, youngcart
from sites import SITES


FIXTURES = Path(__file__).parent / "fixtures"


def parse(module, filename, site_key, page_url="https://example.com/list"):
    html = (FIXTURES / filename).read_text(encoding="utf-8")

    if module is cafe24:
        return module.parse_list_page(html, SITES[site_key])

    return module.parse_list_page(html, SITES[site_key], page_url)


def assert_required_fields(test, products):
    test.assertGreater(len(products), 0)

    for product in products.values():
        test.assertTrue(product["name"])
        test.assertIn(product["status"], ("on_sale", "sold_out"))
        test.assertTrue(product["product_url"].startswith("http"))
        test.assertTrue(product["image_url"].startswith("http"))

        if product["price"] is not None:
            test.assertIsInstance(product["price"], int)


class BaseHelperTest(unittest.TestCase):

    def test_parse_number(self):
        self.assertEqual(base.parse_number("7500.00"), 7500)
        self.assertEqual(base.parse_number("￦ 89,000"), 89000)
        self.assertIsNone(base.parse_number("전화문의"))

    def test_parse_number_skips_quantity_before_won(self):
        # "1쌍 15000원" 의 수량(1)이 아니라 원 앞 금액을 읽는다
        self.assertEqual(base.parse_number("1쌍15000원"), 15000)
        self.assertEqual(base.parse_number("1쌍 20000원 [매장판매가]"), 20000)
        self.assertEqual(base.parse_number("5마리 3,000 원"), 3000)

    def test_parse_number_korean_units(self):
        self.assertEqual(base.parse_number("1쌍 1만5천원"), 15000)
        self.assertEqual(base.parse_number("1쌍2만원"), 20000)
        self.assertEqual(base.parse_number("매장판매가( 1마리 1천원)"), 1000)


class Cafe24LegacySkinTest(unittest.TestCase):

    def test_list_without_anchor_box_id(self):
        products = parse(cafe24, "cafe24/cjfishtv_legacy.html", "cjfishtv")

        assert_required_fields(self, products)
        self.assertEqual(products["178"]["name"], "골덴 구라미")
        self.assertEqual(products["178"]["price"], 3000)

    def test_site_selectors_skip_struck_price(self):
        products = parse(cafe24, "cafe24/animallo_legacy.html", "animallo")

        assert_required_fields(self, products)
        self.assertEqual(products["5436"]["name"], "입문용 비단잉어 1마리 7cm전후급")
        # 36,000원(취소선) 이 아니라 판매가
        self.assertEqual(products["5436"]["price"], 7000)

    def test_price_selector_and_image_fallback(self):
        products = parse(cafe24, "cafe24/goldmoonaqua.html", "goldmoonaqua")

        assert_required_fields(self, products)
        self.assertEqual(products["700"]["price"], 10000)

    def test_df_prl_bem_name_and_price_inquiry(self):
        products = parse(cafe24, "cafe24/liveaqua.html", "liveaqua")

        assert_required_fields(self, products)
        # 이미지 alt("… - 화려한 지느러미와 …") 가 아니라 .df-prl__name 의 상품명
        self.assertEqual(products["1580"]["name"], "알비노골든글라스밸리슈숏리본 선주문가 35만원")
        self.assertEqual(
            products["1580"]["product_url"],
            "https://haedongguppy.cafe24.com/product/detail.html?product_no=1580",
        )
        # 판매가 "문의요망"
        self.assertIsNone(products["1580"]["price"])
        self.assertEqual(products["1576"]["price"], 50000)

    def test_sold_out_without_price(self):
        products = parse(cafe24, "cafe24/corywood.html", "corywood")

        assert_required_fields(self, products)
        # 품절 상품은 목록에 가격이 없다
        self.assertEqual(products["334"]["name"], "그린스트라이프")
        self.assertEqual(products["334"]["status"], "sold_out")
        self.assertIsNone(products["334"]["price"])
        self.assertEqual(products["140"]["status"], "on_sale")
        self.assertEqual(products["140"]["price"], 18000)
        self.assertTrue(all(p["price"] for p in products.values() if p["status"] == "on_sale"))

    def test_spec_rows_in_p_tags(self):
        products = parse(cafe24, "cafe24/parangbada.html", "parangbada")

        assert_required_fields(self, products)
        # "판매가 : 5,000원" 이 li 가 아니라 p 줄에 있다
        self.assertEqual(products["65"]["name"], "그물코쥐치 - white-spotted pigmy filefish")
        self.assertEqual(products["65"]["price"], 5000)
        self.assertTrue(all(p["price"] for p in products.values()))


class GodomallTest(unittest.TestCase):

    def test_godomall5(self):
        site = SITES["suaqua"]
        products = parse(godomall, "godomall/suaqua.html", "suaqua", godomall.category_page_url(site, site["categories"][0], 1))

        assert_required_fields(self, products)
        product = products["1000009710"]
        self.assertEqual(product["name"], "골든 코이 구피 1쌍 루돌프 구피")
        self.assertEqual(product["price"], 7500)
        self.assertEqual(
            product["product_url"],
            "https://www.suaqua.co.kr/goods/goods_view.php?goodsNo=1000009710",
        )

    def test_legacy_soldout_strike_and_banner(self):
        url = "https://www.prfish.com/shop/goods/goods_list.php?category=013&page=1"
        products = parse(godomall, "godomall/prfish_legacy.html", "prfish", url)

        assert_required_fields(self, products)
        # 스크롤 배너 링크는 상품이 아니다
        self.assertNotIn("19811", products)
        # 정가 95,500(취소선) 대신 판매가
        self.assertEqual(products["13026"]["price"], 89000)
        self.assertEqual(products["24985"]["status"], "sold_out")
        self.assertEqual(
            products["13026"]["image_url"],
            "https://www.prfish.com/shop/data/goods/1526535052207m0.jpg",
        )


class ImwebTest(unittest.TestCase):

    def test_product_properties_json(self):
        products = parse(imweb, "imweb/appsweb.html", "appsweb")

        assert_required_fields(self, products)
        self.assertEqual(products[985]["price"], 12000)
        self.assertEqual(products[985]["product_url"], "https://fish.appsweb.kr/shop_view/?idx=985")

    def test_sold_out_icon(self):
        products = parse(imweb, "imweb/sutoryaqua.html", "sutoryaqua")

        assert_required_fields(self, products)
        self.assertTrue(any(p["status"] == "sold_out" for p in products.values()))


class MakeshopTest(unittest.TestCase):

    def test_name_outside_link_and_banner(self):
        products = parse(makeshop, "makeshop/gaseongaqua.html", "gaseongaqua", "http://www.gaseongaqua.co.kr/shop/shopbrand.html")

        assert_required_fields(self, products)
        self.assertNotIn("1337013", products)
        self.assertEqual(products["1431350"]["name"], "고정구피 알비노 풀레드 리본 구피 1쌍")
        self.assertEqual(products["1431350"]["price"], 30000)

    def test_prd_name_class(self):
        products = parse(makeshop, "makeshop/aquapet.html", "aquapet", "http://www.aquapet.co.kr/shop/shopbrand.html")

        assert_required_fields(self, products)
        self.assertEqual(products["1124087"]["name"], "아쿠아펫 생이새우 50+20마리+덤")
        self.assertEqual(products["1124087"]["price"], 10000)


    def test_sold_out_image_selector(self):
        products = parse(makeshop, "makeshop/greenfish.html", "greenfish", "http://www.greenfish.co.kr/shop/shopbrand.html")

        assert_required_fields(self, products)
        # 품절 표시가 alt 없는 ic_no.gif 이미지
        self.assertEqual(products["4479"]["status"], "sold_out")
        self.assertEqual(products["4479"]["price"], 15000)
        self.assertEqual(sum(p["status"] == "sold_out" for p in products.values()), 4)
        self.assertEqual(products["1588"]["status"], "on_sale")

    def test_https_images(self):
        site = SITES["greenfish"]
        products = parse(makeshop, "makeshop/aquapet.html", "greenfish", "http://www.greenfish.co.kr/shop/shopbrand.html")
        products = base.upgrade_image_urls(products, site)

        assert_required_fields(self, products)
        self.assertTrue(all(p["image_url"].startswith("https://www.greenfish.co.kr/") for p in products.values()))

    def test_http_images_kept_without_option(self):
        products = parse(makeshop, "makeshop/aquapet.html", "aquapet", "http://www.aquapet.co.kr/shop/shopbrand.html")
        products = base.upgrade_image_urls(products, SITES["aquapet"])

        self.assertTrue(all(p["image_url"].startswith("http://") for p in products.values()))


class YoungcartTest(unittest.TestCase):

    def test_price_inquiry_is_none(self):
        products = parse(youngcart, "youngcart/sinbiaqua.html", "sinbiaqua")

        assert_required_fields(self, products)
        # "전화문의"
        self.assertIsNone(products["1691573806"]["price"])

    def test_price_with_quantity_text(self):
        products = parse(youngcart, "youngcart/sinbiaqua.html", "sinbiaqua")

        # "1쌍 1만5천원" / "1쌍2만원"
        self.assertEqual(products["1791630664"]["price"], 15000)
        self.assertEqual(products["1791629351"]["price"], 20000)

    def test_custom_detail_path_and_placeholder_price(self):
        products = parse(youngcart, "youngcart/saqua.html", "saqua")

        assert_required_fields(self, products)
        product = products["1751313376"]
        self.assertEqual(product["product_url"], "https://www.saqua.kr/shop/item.php?it_id=1751313376")
        # 1111111111 같은 "가격 문의" 자리값은 가격으로 보지 않는다
        self.assertTrue(all(p["price"] is None or p["price"] < base.MAX_PRICE for p in products.values()))


class MonsterhouseTest(unittest.TestCase):

    def parse_product(self, product_id):
        html = (FIXTURES / f"monsterhouse/products_{product_id}.html").read_text(encoding="utf-8")
        return monsterhouse.parse_product_page(html, SITES["monsterhouse"], product_id)

    def test_on_sale_with_discount(self):
        product = self.parse_product(392)

        self.assertEqual(product["name"], "마인 여과재 4L (3kg)")
        self.assertEqual(product["status"], "on_sale")
        # 정가 50000 / 할인가 47000
        self.assertEqual(product["price"], 47000)
        self.assertEqual(product["product_url"], "http://monsterhouse.kr/products/392")
        self.assertTrue(product["image_url"].startswith("https://themonster.cdnpro.kr/upload/data/products/"))
        self.assertEqual(product["categories"], ["기타"])

    def test_sold_out(self):
        product = self.parse_product(103)

        self.assertEqual(product["name"], "청용 20cm")
        self.assertEqual(product["status"], "sold_out")
        self.assertEqual(product["price"], 130000)
        self.assertEqual(product["categories"], ["생물"])

    def test_missing_product_number(self):
        self.assertIsNone(self.parse_product(5))

    def test_unknown_category_is_skipped(self):
        html = (FIXTURES / "monsterhouse/products_392.html").read_text(encoding="utf-8")
        site = {**SITES["monsterhouse"], "categories": []}

        self.assertIsNone(monsterhouse.parse_product_page(html, site, 392))


class DurianTest(unittest.TestCase):

    def test_list_page(self):
        products = parse(
            durian, "durian/wpet.html", "wpet",
            "https://www.wpet.co.kr/?act=shop.goods_list&GC=GD06",
        )

        assert_required_fields(self, products)
        self.assertEqual(len(products), 78)
        product = products["1838"]
        self.assertEqual(product["name"], "아마존 바이오 스펀지필터 HJ-50")
        self.assertEqual(product["price"], 11500)
        # 목록 링크의 GC(분류) 값은 빼고 저장
        self.assertEqual(product["product_url"], "https://www.wpet.co.kr/?act=shop.goods_view&CM=1838")

    def test_sold_out(self):
        products = parse(durian, "durian/wpet.html", "wpet")

        sold_out = [p for p in products.values() if p["status"] == "sold_out"]
        self.assertEqual(len(sold_out), 8)


if __name__ == "__main__":
    unittest.main()
