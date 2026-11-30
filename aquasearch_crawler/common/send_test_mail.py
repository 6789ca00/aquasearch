"""
메일 설정 확인용: 짧은 시험 메일을 보낸다

    python -m common.send_test_mail
"""

import socket

from dotenv import load_dotenv

from common.mailer import send_mail


def main():
    load_dotenv()

    sent = send_mail(
        "[시험] AquaSearch 보고서 메일 설정 확인",
        f"{socket.gethostname()} 에서 보낸 시험 메일입니다. 이 메일이 보이면 보고서 메일 설정이 맞습니다.",
    )

    if not sent:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
