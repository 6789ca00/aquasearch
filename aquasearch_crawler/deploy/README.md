# EC2 자동 수집 + 보고서 메일

매일 새벽 4시(한국 시간)에 EC2가 `python main.py all` 을 돌리고, 끝나면 보고서를 메일로 보낸다.

```
systemd 타이머 (04:00 KST)
  └ deploy/run_crawl.sh        겹쳐 실행 막기, 로그 파일, 30일 지난 로그 정리
      └ main.py all            73곳 수집 → DB 저장 → 오래된 상품 정리
          └ 보고서              reports/*.json 저장 + 메일 (로그 첨부)
      └ (파이썬이 죽으면) common/crash_notice.py   실패 메일
```

## 보고서 내용

- 제목: `[정상]` 또는 `[확인 필요]`, 성공한 쇼핑몰 수, 저장한 상품 수
- **확인할 것**: 수집 실패한 쇼핑몰, 지난번보다 상품이 절반 넘게 줄어든 쇼핑몰(사이트 개편으로 크롤러가 깨졌을 수 있음), 0개인 쇼핑몰, 정리 단계 실패
- 쇼핑몰별 표: 저장 수, 지난번 대비, 오류 상품 수, 걸린 시간 (문제 있는 곳이 위로)
- 첨부: 그날 실행 로그 (카테고리별 실패 등 자세한 내용)

## 1. EC2 만들기 (AWS 콘솔)

| 항목 | 값 |
|---|---|
| 리전 | 아시아 태평양(서울) ap-northeast-2 |
| AMI | Ubuntu Server 24.04 LTS |
| 유형 | t3.small (메모리 2GB, Playwright 크롬 때문에 t3.micro 는 빠듯함) |
| 키 페어 | 새로 만들어 `.pem` 저장 |
| 보안 그룹 | 인바운드는 SSH(22) 를 **내 IP** 에서만. 웹 서버가 아니므로 다른 포트는 열지 않음 |
| 스토리지 | 20GB gp3 |

## 2. 메일 준비 (둘 중 하나)

- **Gmail** (간단): Google 계정 → 보안 → 2단계 인증 켜기 → '앱 비밀번호' 만들기
- **Amazon SES**: SES 콘솔에서 보내는 주소 인증 → SMTP 자격 증명 만들기
  (샌드박스에서는 받는 주소도 인증해야 함)

`deploy/env.example` 을 보고 `.env` 에 `REPORT_TO`, `SMTP_*` 를 더한다.

## 3. 올리고 설치

내 컴퓨터에서:

```bash
cd aquasearch_crawler
./deploy/upload.sh ubuntu@<EC2 공인 IP> ~/.ssh/aquasearch.pem
```

EC2 에서:

```bash
ssh -i ~/.ssh/aquasearch.pem ubuntu@<EC2 공인 IP>
cd ~/aquasearch_crawler
./deploy/setup_ec2.sh
.venv/bin/python -m common.send_test_mail        # 시험 메일이 오는지 확인
sudo systemctl start --no-block aquasearch-crawl.service   # 첫 수집을 지금 바로
journalctl -u aquasearch-crawl -f                # 진행 상황
```

## 평소에 쓰는 명령 (EC2)

| 하고 싶은 것 | 명령 |
|---|---|
| 다음 실행 시각 | `systemctl list-timers aquasearch-crawl.timer` |
| 지금 바로 수집 | `sudo systemctl start --no-block aquasearch-crawl.service` |
| 마지막 실행 기록 | `journalctl -u aquasearch-crawl -n 200` |
| 로그 파일 | `ls ~/aquasearch_crawler/logs` |
| 자동 수집 멈추기 | `sudo systemctl disable --now aquasearch-crawl.timer` |
| 시각 바꾸기 | `deploy/aquasearch-crawl.timer` 의 `OnCalendar` 수정 후 `./deploy/setup_ec2.sh` |

`sites.py` 등 코드를 고친 뒤에는 `upload.sh` 로 다시 올리면 다음 실행부터 반영된다
(`requirements.txt` 가 바뀌었으면 `setup_ec2.sh` 도 다시 실행).
