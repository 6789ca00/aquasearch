"""
기존 shop_products 의 Cafe24 상품 URL을 정규화된 형태로 바꾼다.

    before: https://chunjane.com/product/이름/637/category/279/display/1/
            https://healingaqua.co.kr//product/detail.html?product_no=4750&cate_no=238&display_group=1
    after : https://chunjane.com/product/detail.html?product_no=637

같은 상품이 카테고리별로 여러 행이 되어 있으면 한 행으로 합친다.
  - search_item_id 가 지정된 행을 우선 남기고, 그다음은 가장 최근 크롤링 행
  - 남는 행에 search_item_id 가 없으면 지워지는 행의 값을 물려받는다

사용법:
    python -m tools.migrate_cafe24_urls            # 변경 내용만 출력 (DB 수정 없음)
    python -m tools.migrate_cafe24_urls --apply    # 실제 반영
"""

import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

from platforms.cafe24 import canonical_product_url
from sites import SITES


PRODUCT_NO_PATTERNS = [
    re.compile(r"[?&]product_no=(\d+)"),
    re.compile(r"/product/[^/]+/(\d+)(?:/|$)"),
]

PAGE_SIZE = 1000
BATCH_SIZE = 500


def extract_product_no(url):
    for pattern in PRODUCT_NO_PATTERNS:
        match = pattern.search(url or "")

        if match:
            return match.group(1)

    return None


def fetch_rows(supabase, shop_id):
    rows = []
    start = 0

    while True:
        response = (
            supabase
            .table("shop_products")
            .select("*")
            .eq("shop_id", shop_id)
            .order("id")
            .range(start, start + PAGE_SIZE - 1)
            .execute()
        )

        rows.extend(response.data)

        if len(response.data) < PAGE_SIZE:
            return rows

        start += PAGE_SIZE


def plan_shop(site, rows):
    """returns (updates, delete_ids, unknown_rows)"""

    groups = defaultdict(list)
    unknown = []

    for row in rows:
        product_no = extract_product_no(row["product_url"])

        if product_no is None:
            unknown.append(row)
            continue

        groups[canonical_product_url(site["base_url"], product_no)].append(row)

    updates = []
    delete_ids = []

    for url, group in groups.items():
        group.sort(
            key=lambda row: (
                row["search_item_id"] is not None,
                row["last_crawled_at"],
            ),
            reverse=True,
        )

        keeper = dict(group[0])
        others = group[1:]

        if keeper["search_item_id"] is None:
            for row in others:
                if row["search_item_id"] is not None:
                    keeper["search_item_id"] = row["search_item_id"]
                    break

        delete_ids.extend(row["id"] for row in others)

        if (
            keeper["product_url"] != url
            or keeper["search_item_id"] != group[0]["search_item_id"]
        ):
            keeper["product_url"] = url
            updates.append(keeper)

    return updates, delete_ids, unknown


def chunks(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def apply_shop(supabase, updates, delete_ids):
    # 정규화 URL이 겹치지 않도록 중복 행을 먼저 지운다
    for ids in chunks(delete_ids, BATCH_SIZE):
        supabase.table("shop_products").delete().in_("id", ids).execute()

    for rows in chunks(updates, BATCH_SIZE):
        supabase.table("shop_products").upsert(rows, on_conflict="id").execute()


def main():
    apply = "--apply" in sys.argv

    load_dotenv()
    supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])

    print("모드:", "반영 (--apply)" if apply else "미리보기 (DB 수정 없음)")

    sites = {
        key: site for key, site in SITES.items()
        if site["platform"] == "cafe24"
    }
    rows_by_site = {
        key: fetch_rows(supabase, site["shop_id"])
        for key, site in sites.items()
    }

    if apply:
        # 수정 전에 대상 행 전체를 백업 (복구: 이 파일의 행을 upsert)
        backup_path = Path("backups") / (
            f"shop_products_{datetime.now():%Y%m%d_%H%M%S}.json"
        )
        backup_path.parent.mkdir(exist_ok=True)
        backup_path.write_text(
            json.dumps(rows_by_site, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
        print(f"백업: {backup_path} ({sum(map(len, rows_by_site.values()))}행)")

    for key, site in sites.items():
        rows = rows_by_site[key]
        updates, delete_ids, unknown = plan_shop(site, rows)

        print(
            f"\n[{key}] 전체 {len(rows)}행 / URL 변경 {len(updates)}행 / "
            f"중복 삭제 {len(delete_ids)}행 / 상품번호 없음 {len(unknown)}행"
        )

        for row in updates[:2]:
            print(f"    {row['id']}: → {row['product_url']}")

        for row in unknown[:3]:
            print(f"    상품번호 없음 {row['id']}: {row['product_url']}")

        if apply and (updates or delete_ids):
            apply_shop(supabase, updates, delete_ids)
            print("    반영 완료")


if __name__ == "__main__":
    main()
