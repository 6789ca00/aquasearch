"""
실행:
    python -m unittest tests.test_migrate_cafe24_urls
"""

import unittest

from tools.migrate_cafe24_urls import extract_product_no, plan_shop


SITE = {"base_url": "https://chunjane.com"}
CANONICAL = "https://chunjane.com/product/detail.html?product_no=637"


def row(id, url, search_item_id=None, crawled="2026-10-01"):
    return {
        "id": id,
        "product_url": url,
        "search_item_id": search_item_id,
        "last_crawled_at": crawled,
    }


class ExtractProductNoTest(unittest.TestCase):

    def test_formats(self):
        self.assertEqual(
            extract_product_no("https://chunjane.com/product/이름/637/category/279/display/1/"),
            "637",
        )
        self.assertEqual(
            extract_product_no(
                "https://healingaqua.co.kr//product/detail.html"
                "?product_no=4750&cate_no=238&display_group=1"
            ),
            "4750",
        )
        self.assertIsNone(extract_product_no("https://chunjane.com/"))


class PlanShopTest(unittest.TestCase):

    def test_single_row_is_rewritten(self):
        updates, delete_ids, unknown = plan_shop(SITE, [
            row(1, "https://chunjane.com/product/a/637/category/279/display/1/"),
        ])

        self.assertEqual([u["product_url"] for u in updates], [CANONICAL])
        self.assertEqual(delete_ids, [])
        self.assertEqual(unknown, [])

    def test_already_canonical_is_untouched(self):
        updates, delete_ids, _ = plan_shop(SITE, [row(1, CANONICAL)])

        self.assertEqual(updates, [])
        self.assertEqual(delete_ids, [])

    def test_duplicates_keep_row_with_search_group(self):
        updates, delete_ids, _ = plan_shop(SITE, [
            row(1, "https://chunjane.com/product/a/637/category/279/display/1/", crawled="2026-10-31"),
            row(2, "https://chunjane.com/product/a/637/category/432/display/1/", search_item_id=7),
        ])

        self.assertEqual(delete_ids, [1])
        self.assertEqual(updates[0]["id"], 2)
        self.assertEqual(updates[0]["search_item_id"], 7)

    def test_latest_row_inherits_search_group(self):
        updates, delete_ids, _ = plan_shop(SITE, [
            row(1, "https://chunjane.com/product/a/637/category/279/display/1/", crawled="2026-10-31"),
            row(2, "https://chunjane.com/product/a/637/category/432/display/1/", crawled="2026-09-01"),
            row(3, CANONICAL, crawled="2026-08-01"),
        ])

        self.assertEqual(updates[0]["id"], 1)
        self.assertEqual(updates[0]["product_url"], CANONICAL)
        self.assertEqual(sorted(delete_ids), [2, 3])

    def test_url_without_product_no_is_reported(self):
        _, _, unknown = plan_shop(SITE, [row(1, "https://chunjane.com/")])

        self.assertEqual([r["id"] for r in unknown], [1])


if __name__ == "__main__":
    unittest.main()
