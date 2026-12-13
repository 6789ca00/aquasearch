#!/usr/bin/env bash
# 내 컴퓨터 → 수집 서버로 크롤러 코드와 .env 올리기
#
#   ./deploy/upload.sh <사용자>@<서버 주소> [키 파일]
#   ./deploy/upload.sh <ssh 설정의 Host 이름>          (GCP: gcloud compute config-ssh 가 만들어 준다)
#
# .venv, 백업, 로그, 보고서는 올리지 않는다 (서버의 로그·보고서도 지우지 않는다).

set -euo pipefail

if [ $# -lt 1 ]; then
    echo "사용법: $0 <사용자>@<서버 주소> [키 파일]"
    exit 1
fi

TARGET="$1"
KEY="${2:-}"
SSH="ssh"
[ -n "$KEY" ] && SSH="ssh -i $KEY"

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"

rsync -az --delete -e "$SSH" \
    --exclude '.venv/' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude 'backups/' \
    --exclude 'logs/' \
    --exclude 'reports/' \
    --exclude '.env.local-backup' \
    "$APP_DIR/" "$TARGET:aquasearch_crawler/"

$SSH "$TARGET" 'chmod 600 ~/aquasearch_crawler/.env 2>/dev/null; chmod +x ~/aquasearch_crawler/deploy/*.sh'

echo "올리기 끝. 처음이면 서버에서: cd ~/aquasearch_crawler && ./deploy/setup_server.sh --power-off"
