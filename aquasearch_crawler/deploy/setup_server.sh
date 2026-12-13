#!/usr/bin/env bash
# 수집 서버 (Ubuntu 22.04 / 24.04) 에서 한 번 실행: 파이썬 환경, 크롬(Playwright), 타이머 설치
#
#   cd ~/aquasearch_crawler && ./deploy/setup_server.sh --power-off   # 수집할 때만 켜는 클라우드 VM
#   cd ~/aquasearch_crawler && ./deploy/setup_server.sh               # 늘 켜져 있는 미니PC
#
# --power-off 를 주면 수집이 끝날 때 VM 을 끈다 (deploy/power_off.sh).
# 코드를 다시 올린 뒤 다시 돌려도 된다 (이미 있는 것은 건너뛴다).

set -euo pipefail

POWER_OFF=0
case "${1:-}" in
    --power-off) POWER_OFF=1 ;;
    "") ;;
    *) echo "사용법: $0 [--power-off]"; exit 1 ;;
esac

APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$APP_DIR"

echo "== 1. 시스템 패키지"
sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip rsync xvfb xauth

echo "== 2. 메모리가 작은 인스턴스를 위한 스왑 2GB"
if ! swapon --show | grep -q /swapfile; then
    sudo fallocate -l 2G /swapfile
    sudo chmod 600 /swapfile
    sudo mkswap /swapfile
    sudo swapon /swapfile
    grep -q '/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
fi

echo "== 3. 파이썬 가상환경"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

echo "== 4. Playwright 크롬 (medifish, jdaqua 크롤러가 사용)"
sudo .venv/bin/python -m playwright install-deps chromium
.venv/bin/python -m playwright install chromium

echo "== 5. .env 확인"
if [ ! -f .env ]; then
    echo "!! .env 가 없습니다. deploy/env.example 을 참고해 만든 뒤 다시 실행하세요."
    exit 1
fi
chmod 600 .env
for name in SUPABASE_URL SUPABASE_KEY REPORT_TO SMTP_HOST SMTP_USER SMTP_PASSWORD; do
    grep -q "^$name=." .env || echo "!! .env 에 $name 이 비어 있습니다."
done

echo "== 6. systemd 타이머 (04:00 한국 시간)"
chmod +x deploy/run_crawl.sh deploy/power_off.sh
mkdir -p logs reports
USER_NAME="$(whoami)"
DROP_POWER_OFF=()
[ "$POWER_OFF" -eq 1 ] || DROP_POWER_OFF=(-e '/power_off\.sh/d' -e '/setup_server\.sh --power-off/d' -e '/끝나면 VM 을 끈다/d')
sed -e "s#/home/ubuntu/aquasearch_crawler#$APP_DIR#g" -e "s#^User=ubuntu#User=$USER_NAME#" "${DROP_POWER_OFF[@]}" \
    deploy/aquasearch-crawl.service | sudo tee /etc/systemd/system/aquasearch-crawl.service >/dev/null
sudo cp deploy/aquasearch-crawl.timer /etc/systemd/system/aquasearch-crawl.timer
sudo systemctl daemon-reload
sudo systemctl enable --now aquasearch-crawl.timer

echo
echo "설치 끝. 다음 실행 예정:"
systemctl list-timers aquasearch-crawl.timer --no-pager
echo
echo "메일만 먼저 확인:   .venv/bin/python -m common.send_test_mail"
echo "지금 바로 수집:     sudo systemctl start --no-block aquasearch-crawl.service"
if [ "$POWER_OFF" -eq 1 ]; then
    echo "                    (끝나면 VM 이 꺼집니다. 켜 두려면 먼저: touch logs/.keep_on)"
fi
echo "진행 상황 보기:     journalctl -u aquasearch-crawl -f"
