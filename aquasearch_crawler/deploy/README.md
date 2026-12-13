# 자동 수집 + 보고서 메일

수집 서버가 `python main.py all` 을 돌리고 보고서를 메일로 보낸다. 우분투 서버면 어디서든 같은 스크립트로 돈다.

- **지금: GCP VM**. 수집하는 동안만 켜고, 끝나면 스스로 끈다
- **나중에: 미니PC 등 늘 켜 둔 컴퓨터**. 끄지 않고 매일 04시에 수집만 한다

```
03:40  GCP VM 일정             VM 켜기 (최대 15분 늦을 수 있어 여유를 둔다)
04:00  systemd 타이머
         └ deploy/run_crawl.sh    겹쳐 실행 막기, 가상 화면, 로그 파일, 30일 지난 로그 정리
             └ main.py all        쇼핑몰 수집 → DB 저장 → 오래된 상품 정리
                 └ 보고서          reports/*.json 저장 + 메일 (로그 첨부)
             └ (파이썬이 죽으면)   common/crash_notice.py 실패 메일
05:35쯤  deploy/power_off.sh      VM 끄기 (실패했거나 3시간을 넘겨도 끈다)
08:00  GCP VM 일정             안 꺼졌을 때를 대비해 한 번 더 끄기
```

medifish, jdaqua 크롤러는 화면 있는 크롬을 띄우므로, 서버에서는 `run_crawl.sh` 가 가상 화면(Xvfb)을 붙여 실행한다.

## 비용 (GCP 서울, 매일 1회, 어림값)

e2-small(2GB)을 하루 약 1시간 45분만 켜면 VM, 디스크, 공인 IP를 합쳐 **월 $2~3** 정도다.
24시간 켜 두면 월 $15 안팎이다. 새 계정의 체험 크레딧($300, 90일) 안에서는 실제로 나가는 돈이 없다.

## 보고서 내용

- 제목: `[정상]` 또는 `[확인 필요]`, 성공한 쇼핑몰 수, 저장한 상품 수
- **확인할 것**: 수집 실패한 쇼핑몰, 지난번보다 상품이 절반 넘게 줄어든 쇼핑몰(사이트 개편으로 크롤러가 깨졌을 수 있음), 0개인 쇼핑몰, 정리 단계 실패
- 쇼핑몰별 표: 저장 수, 지난번 대비, 오류 상품 수, 걸린 시간 (문제 있는 곳이 위로)
- 첨부: 그날 실행 로그 (카테고리별 실패 등 자세한 내용)

## 1. GCP 준비 (콘솔)

1. [Google Cloud 콘솔](https://console.cloud.google.com)에서 무료 체험을 시작하고 프로젝트를 만든다 (예: `aquasearch`).
2. 결제 → 예산 및 알림에서 월 $5 예산 알림을 만든다.
3. Compute Engine → VM 인스턴스 (처음이면 API 사용 설정) → **인스턴스 만들기**

| 항목 | 값 |
|---|---|
| 이름 | `aquasearch-crawler` |
| 리전 / 영역 | `asia-northeast3` (서울) / `asia-northeast3-c` |
| 머신 유형 | E2 → **e2-small** (2GB. Playwright 크롬 때문에 e2-micro 는 부족) |
| 부팅 디스크 | **Ubuntu 24.04 LTS**, x86/64, 균형 있는 영구 디스크 **12GB** |
| 방화벽 | HTTP, HTTPS 허용은 **끔** (웹 서버가 아니다) |

4. VM 인스턴스 화면 위쪽 **인스턴스 일정** 탭이 생긴다 → **일정 만들기**
   - 리전 `asia-northeast3`, 시작 **03:40**, 중지 **08:00**, 빈도 매일, 시간대 **Asia/Seoul**
   - 만든 일정을 열어 `aquasearch-crawler` 를 **인스턴스 추가**
5. 일정이 VM 을 켜고 끄려면 **Compute Engine 서비스 에이전트**에게 권한이 있어야 한다.
   빠뜨리면 일정이 아무 말 없이 실패한다. IAM 화면에서
   **Google 제공 역할 부여 포함** 을 체크하면 `service-<프로젝트 번호>@compute-system.iam.gserviceaccount.com` 이 보인다.
   여기에 **Compute 인스턴스 관리자(v1)** 역할을 더한다. 내 계정이 아니라 이 서비스 에이전트에게 줘야 한다.

## 2. VM 에 설치 (브라우저 SSH)

VM 인스턴스 목록에서 `aquasearch-crawler` 의 **SSH** 버튼을 누르면 브라우저에 터미널이 열린다.
코드는 GitHub 에서 받고, 비밀 값이 든 `.env` 는 GitHub 에 없으므로 직접 만든다.

```bash
git clone https://github.com/6789ca00/aquasearch.git
cd aquasearch/aquasearch_crawler
nano .env        # 내 컴퓨터의 aquasearch_crawler/.env 내용을 붙여 넣고 Ctrl+O, Enter, Ctrl+X
./deploy/setup_server.sh --power-off
```

보고서 메일을 받으려면 Gmail 앱 비밀번호를 만들어 `.env` 에 `REPORT_TO`, `SMTP_*` 를 더한다
(`deploy/env.example` 참고). 없어도 수집은 된다.

## 3. 시험 수집

```bash
xvfb-run -a .venv/bin/python main.py medifish     # 화면 있는 크롬 + DB 저장이 되는지 (한 곳만)
.venv/bin/python -m common.send_test_mail          # 메일 설정을 했다면
sudo systemctl start --no-block aquasearch-crawl.service   # 전체 수집 (1시간 35분쯤, 끝나면 VM 이 꺼진다)
journalctl -u aquasearch-crawl -f                  # 진행 상황
```

첫 수집 보고서에서 **0개이거나 실패한 쇼핑몰**을 꼭 본다. 집에서는 되던 곳이 클라우드 IP를 막을 수 있다.
0개로 끝난 쇼핑몰은 실패로 치지 않으므로, 그대로 7일이 지나면 그 쇼핑몰 상품이 DB에서 지워진다.

## 평소에 쓰는 방법

평소에는 꺼져 있다. 들여다보려면 VM 인스턴스 화면에서 **시작**을 누르고 **SSH** 버튼으로 접속한다.
낮에 켜면 수집은 시작되지 않는다. 다 쓴 뒤 **중지**를 누른다. 잊어도 다음 날 수집이 끝나면 꺼진다.

| 하고 싶은 것 | 방법 |
|---|---|
| 지금 바로 수집 (끝나면 꺼짐) | `sudo systemctl start --no-block aquasearch-crawl.service` |
| 수집이 끝나도 켜 두기 | `touch ~/aquasearch/aquasearch_crawler/logs/.keep_on` (다 쓰면 꼭 지운다. 08:00 끄기는 그대로 동작) |
| 마지막 실행 기록 | `journalctl -u aquasearch-crawl -n 200` |
| 로그 파일 | `ls ~/aquasearch/aquasearch_crawler/logs` |
| 자동 수집 멈추기 | VM 인스턴스 일정에서 VM 을 빼거나 일정 삭제 |
| 시각 바꾸기 | 일정, `deploy/aquasearch-crawl.timer` 의 `OnCalendar` 를 함께 바꾼다. 켜는 시각은 수집 20분 전 |

7일 넘게 수집되지 않은 상품은 지워지므로 수집 간격은 사흘 이내로 둔다.
체험 기간(90일)이 끝나기 전에 유료 계정으로 바꾸거나 미니PC 로 옮긴다. 체험이 끝나면 VM 이 멈춘다.

크롤러 코드를 고쳐 GitHub 에 올린 뒤에는 VM 에서 `git pull` 해야 다음 실행부터 반영된다
(`requirements.txt` 가 바뀌었으면 `./deploy/setup_server.sh --power-off` 도 다시 실행).
웹과 DB 변경은 VM 과 상관없다.

## 미니PC 로 옮길 때

우분투를 설치하고 SSH 로 접속할 수 있게 한 뒤:

```bash
git clone https://github.com/6789ca00/aquasearch.git && cd aquasearch/aquasearch_crawler
nano .env                     # GCP 때와 같은 내용
./deploy/setup_server.sh      # --power-off 없이 (꺼지면 안 되므로)
```

늘 켜져 있으므로 매일 04:00 에 수집만 하고 끄지 않는다. 다 옮긴 뒤 GCP VM 과 디스크를 삭제한다.
