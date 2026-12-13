#!/usr/bin/env bash
# 전체 수집 한 번 실행 (systemd 타이머가 부른다. 손으로 돌려도 된다)
#
#   ./deploy/run_crawl.sh
#
# - logs/crawl_YYYYMMDD_HHMM.log 에 실행 기록을 남기고 보고서 메일에 붙인다
# - 이전 실행이 아직 돌고 있으면 겹쳐 돌지 않고 끝낸다
# - 파이썬이 보고서도 못 보내고 죽으면 crash_notice 로 실패 메일을 보낸다
# - 30일 지난 로그·보고서는 지운다

set -uo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"

mkdir -p logs reports

exec 9>"$APP_DIR/logs/.crawl.lock"
if ! flock -n 9; then
    echo "이전 수집이 아직 실행 중이라 이번 실행은 건너뜁니다."
    exit 0
fi

export TZ=Asia/Seoul
export PYTHONUNBUFFERED=1
LOG_FILE="$APP_DIR/logs/crawl_$(date +%Y%m%d_%H%M).log"
export CRAWL_LOG_FILE="$LOG_FILE"

PYTHON="$APP_DIR/.venv/bin/python"

# medifish, jdaqua 는 화면 있는 크롬을 띄운다. 서버에는 화면이 없으므로 가상 화면(Xvfb)을 쓴다
DISPLAY_WRAPPER=()
if [ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null; then
    DISPLAY_WRAPPER=(xvfb-run -a)
fi

"${DISPLAY_WRAPPER[@]}" "$PYTHON" main.py all 2>&1 | tee "$LOG_FILE"
status=${PIPESTATUS[0]}

if [ "$status" -ne 0 ]; then
    echo "수집이 비정상 종료했습니다 (종료 코드 $status)." | tee -a "$LOG_FILE"
    "$PYTHON" -m common.crash_notice "$status" "$LOG_FILE"
fi

find logs -name 'crawl_*.log' -mtime +30 -delete
find reports -name '2*.json' -mtime +30 -delete

exit "$status"
