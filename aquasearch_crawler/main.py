import os
import sys
import time
from datetime import datetime, timezone

from dotenv import load_dotenv
from supabase import create_client

from crawler_registry import CRAWLERS

from common.normalize import normalize_products
from common.validate import validate_products
from common.upsert import upsert_products
from common.mailer import send_mail
from common.report import (
    build_report,
    load_previous,
    render_html,
    render_text,
    save_report,
    subject_line,
)


# ============================================================
# 1. 환경 변수 및 Supabase
# ============================================================

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError(
        "SUPABASE_URL 또는 SUPABASE_KEY 환경 변수가 없습니다."
    )

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


# ============================================================
# 2. 파이프라인
# ============================================================

def run_pipeline(shop_key):
    """보고서에 쓸 결과(상품 수 등)를 돌려준다."""

    config = CRAWLERS[shop_key]

    shop_name = config["name"]
    crawler = config["crawler"]
    shop_id = config["shop_id"]

    print("\n" + "=" * 60)
    print(f"{shop_name} 파이프라인")
    print("=" * 60)

    # --------------------------------------------------------
    # 크롤링
    # --------------------------------------------------------

    print("\n[크롤링]")

    raw_products = crawler()

    for product in raw_products:
        product.setdefault("categories", config.get("categories", []))

    print(f"크롤링 상품 수: {len(raw_products)}개")

    # --------------------------------------------------------
    # 정제
    # --------------------------------------------------------

    print("\n[정제]")

    normalized_products = normalize_products(
        raw_products
    )

    print(f"정제 상품 수: {len(normalized_products)}개")

    # --------------------------------------------------------
    # 검증
    # --------------------------------------------------------

    print("\n[검증]")

    valid_products, invalid_products, warnings = validate_products(
        normalized_products
    )

    print(f"정상 상품: {len(valid_products)}개")
    print(f"오류 상품: {len(invalid_products)}개")
    print(f"경고 상품: {len(warnings)}개")

    # --------------------------------------------------------
    # 경고
    # --------------------------------------------------------

    if warnings:

        print("\n[경고 상품]")

        for warning in warnings[:10]:
            print(warning)

    # --------------------------------------------------------
    # 오류
    # --------------------------------------------------------

    if invalid_products:

        print("\n[오류 상품]")

        for invalid in invalid_products[:10]:
            print(invalid)

    # --------------------------------------------------------
    # 정상 상품 샘플
    # --------------------------------------------------------

    print("\n[정상 상품 샘플]")

    for product in valid_products[:5]:
        print(product)

    # --------------------------------------------------------
    # DB 저장
    # --------------------------------------------------------

    print("\n[DB 저장]")

    result = upsert_products(
        supabase,
        shop_id,
        valid_products
    )

    print(f"DB 저장 결과: {len(result)}개")

    print("\n" + "=" * 60)
    print(f"{shop_name} 완료")
    print("=" * 60)

    return {
        "crawled": len(raw_products),
        "valid": len(valid_products),
        "invalid": len(invalid_products),
        "warnings": len(warnings),
        "saved": len(result),
    }


# ============================================================
# 3. 전체 수집 뒤 정리
# ============================================================

# 이 날짜 넘게 수집되지 않은 상품은 쇼핑몰에서 내려간 것으로 본다
STALE_DAYS = 7


def clean_up(failed):

    print("\n[정리]")

    # 이번에 수집하지 못한 쇼핑몰의 상품은 지우지 않는다
    skip_shop_ids = [CRAWLERS[key]["shop_id"] for key in failed]

    deleted = supabase.rpc(
        "delete_stale_products",
        {"days": STALE_DAYS, "skip_shop_ids": skip_shop_ids}
    ).execute()

    print(f"{STALE_DAYS}일 넘게 수집되지 않은 상품 삭제: {deleted.data}개")

    # 검색 오타 보정에 쓰는 단어 목록 (product_tokens)
    supabase.rpc("refresh_product_tokens").execute()

    print("단어 목록 갱신 완료")

    return deleted.data


# ============================================================
# 4. 전체 수집 + 보고서
# ============================================================

def run_one(key):
    started = time.monotonic()
    result = {"key": key, "name": CRAWLERS[key]["name"], "ok": True, "error": None,
              "crawled": 0, "valid": 0, "invalid": 0, "warnings": 0, "saved": 0}

    try:
        result.update(run_pipeline(key))
    except Exception as error:
        result["ok"] = False
        result["error"] = f"{type(error).__name__}: {error}"
        print(f"\n[{key}] 파이프라인 실패: {error}")

    result["seconds"] = round(time.monotonic() - started)
    return result


def run_all(log_file=None):

    started_at = datetime.now(timezone.utc)
    previous = load_previous()

    # 한 쇼핑몰이 실패해도 나머지는 계속 수집
    results = [run_one(key) for key in CRAWLERS]

    failed = [result["key"] for result in results if not result["ok"]]

    if failed:
        print(f"\n실패한 쇼핑몰: {', '.join(failed)}")

    cleanup = {"deleted": None, "error": None}

    try:
        cleanup["deleted"] = clean_up(failed)
    except Exception as error:
        cleanup["error"] = f"{type(error).__name__}: {error}"
        print(f"\n[정리] 실패: {error}")

    report = build_report(results, cleanup, started_at, datetime.now(timezone.utc), previous)
    path = save_report(report)

    print(f"\n보고서 저장: {path}")
    print("\n" + render_text(report))

    try:
        send_mail(
            subject_line(report),
            render_text(report),
            render_html(report),
            attachments=[log_file] if log_file else [],
        )
    except Exception as error:
        print(f"\n보고서 메일 보내기 실패: {error}")

    return report


# ============================================================
# 5. 실행
# ============================================================

def main():

    if len(sys.argv) < 2:

        print("사용법:")
        for key in CRAWLERS:
             print(f"  python main.py {key}")
        print("  python main.py all")

        return

    shop_key = sys.argv[1].lower()

    if shop_key == "all":

        # deploy/run_crawl.sh 가 실행 기록 파일 경로를 넘겨준다 (메일에 첨부)
        run_all(os.getenv("CRAWL_LOG_FILE"))

        return

    if shop_key not in CRAWLERS:

        print(f"알 수 없는 쇼핑몰입니다: {shop_key}")
        print()
        print("사용 가능한 쇼핑몰:")

        for key in CRAWLERS:
            print(f"  - {key}")

        print("  - all")

        return

    run_pipeline(shop_key)


if __name__ == "__main__":
    main()