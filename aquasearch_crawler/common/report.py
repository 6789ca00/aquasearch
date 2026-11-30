"""
전체 수집(python main.py all) 결과 보고서

run_pipeline 이 쇼핑몰마다 돌려주는 결과를 모아
    - reports/YYYYMMDD_HHMM.json 으로 저장하고
    - 메일 제목·본문(텍스트, HTML)을 만든다.

지난 보고서(reports/latest.json)와 상품 수를 비교해
갑자기 크게 줄어든 쇼핑몰을 '확인 필요'로 표시한다 (사이트 개편으로 크롤러가 깨진 경우).
"""

import html
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


KST = timezone(timedelta(hours=9))

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
LATEST = "latest.json"

# 지난번보다 이 비율 넘게 줄면 확인 필요
DROP_RATIO = 0.5
# 너무 작은 쇼핑몰은 몇 개만 빠져도 비율이 커지므로 지난번 상품이 이만큼은 있어야 비교
DROP_MIN_PREVIOUS = 20


# ============================================================
# 1. 저장 / 불러오기
# ============================================================

def load_previous(reports_dir=REPORTS_DIR):
    path = reports_dir / LATEST

    if not path.exists():
        return None

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def save_report(report, reports_dir=REPORTS_DIR):
    reports_dir.mkdir(parents=True, exist_ok=True)

    started = datetime.fromisoformat(report["started_at"]).astimezone(KST)
    path = reports_dir / f"{started:%Y%m%d_%H%M}.json"

    text = json.dumps(report, ensure_ascii=False, indent=2)
    path.write_text(text, encoding="utf-8")
    (reports_dir / LATEST).write_text(text, encoding="utf-8")

    return path


# ============================================================
# 2. 보고서 만들기
# ============================================================

def build_report(results, cleanup, started_at, finished_at, previous=None):
    """
    results: run_pipeline 결과 목록
        {"key", "name", "ok", "error", "crawled", "valid", "invalid", "warnings", "saved", "seconds"}
    cleanup: {"deleted": int | None, "error": str | None}
    """
    previous_saved = {}

    if previous:
        previous_saved = {
            shop["key"]: shop["saved"]
            for shop in previous.get("shops", [])
            if shop.get("ok")
        }

    shops = []

    for result in results:
        shop = dict(result)
        before = previous_saved.get(shop["key"])
        shop["previous_saved"] = before
        shop["dropped"] = bool(
            shop["ok"]
            and before is not None
            and before >= DROP_MIN_PREVIOUS
            and shop["saved"] < before * (1 - DROP_RATIO)
        )
        shops.append(shop)

    ok = [shop for shop in shops if shop["ok"]]

    return {
        "started_at": started_at.isoformat(),
        "finished_at": finished_at.isoformat(),
        "seconds": round((finished_at - started_at).total_seconds()),
        "total_shops": len(shops),
        "ok_shops": len(ok),
        "failed_shops": [shop["key"] for shop in shops if not shop["ok"]],
        "dropped_shops": [shop["key"] for shop in shops if shop["dropped"]],
        "empty_shops": [shop["key"] for shop in ok if shop["saved"] == 0],
        "total_saved": sum(shop["saved"] for shop in ok),
        "total_invalid": sum(shop["invalid"] for shop in ok),
        "previous_total_saved": previous.get("total_saved") if previous else None,
        "cleanup": cleanup,
        "shops": shops,
    }


def needs_attention(report):
    return bool(
        report["failed_shops"]
        or report["dropped_shops"]
        or report["empty_shops"]
        or report["cleanup"].get("error")
    )


# ============================================================
# 3. 메일 글
# ============================================================

def format_duration(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)

    if hours:
        return f"{hours}시간 {minutes}분"

    return f"{minutes}분 {seconds}초"


def format_change(now, before):
    if before is None:
        return ""

    diff = now - before

    if diff == 0:
        return "변화 없음"

    return f"{diff:+,}"


def shop_label(report, key):
    for shop in report["shops"]:
        if shop["key"] == key:
            return f"{shop['name']}({key})"

    return key


def subject_line(report):
    started = datetime.fromisoformat(report["started_at"]).astimezone(KST)
    mark = "[확인 필요]" if needs_attention(report) else "[정상]"

    return (
        f"{mark} AquaSearch 수집 보고서 {started:%m/%d} "
        f"- {report['ok_shops']}/{report['total_shops']}곳 성공, "
        f"상품 {report['total_saved']:,}개"
    )


def attention_lines(report):
    lines = []

    for key in report["failed_shops"]:
        shop = next(s for s in report["shops"] if s["key"] == key)
        lines.append(f"수집 실패: {shop_label(report, key)} - {shop['error']}")

    for key in report["dropped_shops"]:
        shop = next(s for s in report["shops"] if s["key"] == key)
        lines.append(
            f"상품 급감: {shop_label(report, key)} "
            f"{shop['previous_saved']:,}개 → {shop['saved']:,}개"
        )

    for key in report["empty_shops"]:
        lines.append(f"상품 0개: {shop_label(report, key)}")

    if report["cleanup"].get("error"):
        lines.append(f"정리 단계 실패: {report['cleanup']['error']}")

    return lines


def summary_lines(report):
    started = datetime.fromisoformat(report["started_at"]).astimezone(KST)
    deleted = report["cleanup"].get("deleted")
    change = format_change(report["total_saved"], report["previous_total_saved"])

    return [
        f"수집 시각: {started:%Y-%m-%d %H:%M} (한국 시간), 걸린 시간 {format_duration(report['seconds'])}",
        f"쇼핑몰: {report['ok_shops']}/{report['total_shops']}곳 성공",
        f"저장한 상품: {report['total_saved']:,}개" + (f" (지난번 대비 {change})" if change else ""),
        f"오류로 뺀 상품: {report['total_invalid']:,}개",
        f"오래된 상품 삭제: {deleted if deleted is not None else '-'}개",
    ]


def sorted_shops(report):
    # 문제 있는 쇼핑몰을 위로
    return sorted(
        report["shops"],
        key=lambda s: (s["ok"], not s["dropped"], s["saved"] != 0, s["name"]),
    )


def shop_status(shop):
    if not shop["ok"]:
        return "실패"
    if shop["dropped"]:
        return "급감"
    if shop["saved"] == 0:
        return "0개"
    return "정상"


def render_text(report):
    lines = ["AquaSearch 자동 수집 보고서", ""]
    lines += summary_lines(report)

    attention = attention_lines(report)

    lines += ["", "■ 확인할 것"]
    lines += [f"- {line}" for line in attention] or ["- 없음"]

    lines += ["", "■ 쇼핑몰별 결과 (상태 / 저장 / 지난번 대비 / 오류 / 걸린 시간)"]

    for shop in sorted_shops(report):
        if shop["ok"]:
            lines.append(
                f"- [{shop_status(shop)}] {shop['name']}: {shop['saved']:,}개 / "
                f"{format_change(shop['saved'], shop['previous_saved']) or '-'} / "
                f"오류 {shop['invalid']}개 / {format_duration(shop['seconds'])}"
            )
        else:
            lines.append(f"- [실패] {shop['name']}: {shop['error']}")

    lines += ["", "전체 실행 기록은 첨부한 로그 파일에 있습니다."]

    return "\n".join(lines)


STATUS_COLORS = {"실패": "#c62828", "급감": "#ef6c00", "0개": "#ef6c00", "정상": "#2e7d32"}
CELL = "border-bottom:1px solid #ddd;padding:4px 8px"


def td(content, style="", colspan=None):
    # 메일 앱(Gmail 등)은 <style> 을 무시하므로 칸마다 style 을 직접 단다
    span = f" colspan='{colspan}'" if colspan else ""
    return f"<td style='{CELL};{style}'{span}>{content}</td>"


def render_html(report):
    esc = html.escape
    attention = attention_lines(report)
    right = "text-align:right"

    rows = []

    for shop in sorted_shops(report):
        status = shop_status(shop)
        cells = [
            td(status, f"color:{STATUS_COLORS[status]};font-weight:bold"),
            td(esc(shop["name"])),
        ]

        if shop["ok"]:
            cells += [
                td(f"{shop['saved']:,}", right),
                td(esc(format_change(shop["saved"], shop["previous_saved"]) or "-"), right),
                td(str(shop["invalid"]), right),
                td(esc(format_duration(shop["seconds"])), right),
            ]
        else:
            cells.append(td(esc(str(shop["error"])), colspan=4))

        rows.append("<tr>" + "".join(cells) + "</tr>")

    attention_html = (
        "".join(f"<li>{esc(line)}</li>" for line in attention)
        if attention else "<li>없음</li>"
    )
    summary_html = "".join(f"<li>{esc(line)}</li>" for line in summary_lines(report))
    header = "".join(
        f"<th style='{CELL};text-align:left'>{name}</th>"
        for name in ["상태", "쇼핑몰", "저장", "지난번 대비", "오류", "걸린 시간"]
    )

    return f"""\
<html><body style="font-family:sans-serif;font-size:14px;color:#222">
<h2 style="margin-bottom:4px">AquaSearch 자동 수집 보고서</h2>
<ul>{summary_html}</ul>
<h3>확인할 것</h3>
<ul>{attention_html}</ul>
<h3>쇼핑몰별 결과</h3>
<table style="border-collapse:collapse">
<tr>{header}</tr>
{"".join(rows)}
</table>
<p style="color:#777">전체 실행 기록은 첨부한 로그 파일에 있습니다.</p>
</body></html>
"""
