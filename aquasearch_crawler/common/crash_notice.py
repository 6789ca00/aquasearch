"""
main.py 가 보고서를 보내기 전에 죽었을 때 보내는 실패 메일
(예: .env 누락, Supabase 접속 불가, 메모리 부족으로 강제 종료)

    python -m common.crash_notice <종료 코드> <로그 파일>
"""

import sys
from collections import deque
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from common.mailer import send_mail
from common.report import KST


TAIL_LINES = 40


def main():
    load_dotenv()

    status = sys.argv[1] if len(sys.argv) > 1 else "?"
    log_file = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    tail = ""

    if log_file and log_file.exists():
        with log_file.open(encoding="utf-8", errors="replace") as file:
            tail = "".join(deque(file, maxlen=TAIL_LINES))

    now = datetime.now(KST)
    # 137 = 메모리 부족 등으로 강제 종료(SIGKILL)
    hint = "\n메모리 부족으로 강제 종료됐을 수 있습니다 (종료 코드 137)." if status == "137" else ""

    text = (
        f"AquaSearch 자동 수집이 {now:%Y-%m-%d %H:%M} 에 비정상 종료했습니다 (종료 코드 {status}).{hint}\n"
        "보고서를 만들지 못했고, 수집하지 못한 쇼핑몰이 있을 수 있습니다.\n\n"
        f"■ 로그 마지막 {TAIL_LINES}줄\n{tail}"
    )

    send_mail(
        f"[수집 실패] AquaSearch 자동 수집 {now:%m/%d}",
        text,
        attachments=[log_file] if log_file else [],
    )


if __name__ == "__main__":
    main()
