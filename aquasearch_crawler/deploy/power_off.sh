#!/usr/bin/env bash
# 수집이 끝나면 VM 을 끈다 (aquasearch-crawl.service 가 root 로 부른다)
#
# 수집할 때만 켜는 클라우드 VM 용이다. 꺼진 동안에는 VM 과 공인 IP 요금이 나가지 않고,
# 다음 실행 때는 클라우드의 VM 일정이 다시 켠다. 미니PC 에는 설치하지 않는다
# (setup_server.sh 를 --power-off 없이 실행).
#
# 점검하느라 켜 두고 싶으면:   touch logs/.keep_on
# 다시 자동으로 끄려면:        rm logs/.keep_on

set -uo pipefail

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LOCK="$APP_DIR/logs/.crawl.lock"

if [ -e "$APP_DIR/logs/.keep_on" ]; then
    echo "logs/.keep_on 이 있어 끄지 않습니다."
    exit 0
fi

# 손으로 돌린 수집이 아직 실행 중이면 중간에 끊지 않는다
if [ -e "$LOCK" ] && ! flock -n "$LOCK" true; then
    echo "다른 수집이 실행 중이라 끄지 않습니다."
    exit 0
fi

echo "수집이 끝나 VM 을 끕니다."
systemctl poweroff --no-block
