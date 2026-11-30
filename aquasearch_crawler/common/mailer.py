"""
보고서 메일 보내기 (표준 라이브러리 smtplib, 추가 패키지 없음)

.env 설정:
    REPORT_TO       받는 사람 (쉼표로 여러 명)
    SMTP_HOST       예) smtp.gmail.com / email-smtp.ap-northeast-2.amazonaws.com
    SMTP_PORT       587 (STARTTLS, 기본값) 또는 465 (SSL)
    SMTP_USER       Gmail 주소 / SES SMTP 사용자 이름
    SMTP_PASSWORD   Gmail 앱 비밀번호 / SES SMTP 비밀번호
    REPORT_FROM     보내는 사람 (없으면 SMTP_USER)

REPORT_TO 나 SMTP_HOST 가 없으면 메일을 보내지 않고 건너뛴다.
"""

import gzip
import os
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path


# 로그가 크면 gzip 으로 줄여서 붙인다
GZIP_OVER = 2 * 1024 * 1024
# 그래도 이보다 크면 붙이지 않는다 (Gmail 첨부 한도 25MB)
MAX_ATTACHMENT = 15 * 1024 * 1024


def mail_settings():
    recipients = [
        address.strip()
        for address in os.getenv("REPORT_TO", "").split(",")
        if address.strip()
    ]
    host = os.getenv("SMTP_HOST")

    if not recipients or not host:
        return None

    user = os.getenv("SMTP_USER")

    return {
        "to": recipients,
        "host": host,
        "port": int(os.getenv("SMTP_PORT", "587")),
        "user": user,
        "password": os.getenv("SMTP_PASSWORD"),
        "from": os.getenv("REPORT_FROM") or user,
    }


def attach_file(message, path):
    path = Path(path)

    if not path.exists():
        return

    data = path.read_bytes()
    filename = path.name

    if len(data) > GZIP_OVER:
        data = gzip.compress(data)
        filename += ".gz"

    if len(data) > MAX_ATTACHMENT:
        message.set_content(
            message.get_body(("plain",)).get_content()
            + f"\n\n(로그 파일이 너무 커서 붙이지 않았습니다: {path})"
        )
        return

    if filename.endswith(".gz"):
        message.add_attachment(data, maintype="application", subtype="gzip", filename=filename)
    else:
        message.add_attachment(data, maintype="text", subtype="plain", filename=filename)


def build_message(settings, subject, text, html=None, attachments=()):
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings["from"]
    message["To"] = ", ".join(settings["to"])
    message.set_content(text)

    if html:
        message.add_alternative(html, subtype="html")

    for path in attachments:
        attach_file(message, path)

    return message


def send_mail(subject, text, html=None, attachments=()):
    """보냈으면 True, 설정이 없어 건너뛰면 False. 보내다 실패하면 예외."""
    settings = mail_settings()

    if not settings:
        print("메일 설정(REPORT_TO, SMTP_HOST)이 없어 보고서를 보내지 않습니다.")
        return False

    message = build_message(settings, subject, text, html, attachments)
    context = ssl.create_default_context()

    if settings["port"] == 465:
        server = smtplib.SMTP_SSL(settings["host"], settings["port"], context=context, timeout=30)
    else:
        server = smtplib.SMTP(settings["host"], settings["port"], timeout=30)

    with server:
        if settings["port"] != 465:
            server.starttls(context=context)

        if settings["user"]:
            server.login(settings["user"], settings["password"])

        server.send_message(message)

    print(f"보고서 메일 보냄: {', '.join(settings['to'])}")
    return True
