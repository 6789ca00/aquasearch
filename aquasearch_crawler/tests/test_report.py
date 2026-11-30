"""
수집 보고서 / 메일 만들기 테스트 (네트워크·DB 없이)

실행:
    python -m unittest tests.test_report
"""

import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from common import mailer, report


START = datetime(2026, 11, 22, 19, 0, tzinfo=timezone.utc)   # 한국 시간 11/23 04:00
END = START + timedelta(minutes=83, seconds=5)


def shop(key, saved, ok=True, error=None, invalid=0):
    return {"key": key, "name": key.upper(), "ok": ok, "error": error,
            "crawled": saved, "valid": saved, "invalid": invalid,
            "warnings": 0, "saved": saved, "seconds": 61}


class BuildReportTest(unittest.TestCase):

    def test_marks_failed_dropped_and_empty_shops(self):
        previous = {"total_saved": 1200, "shops": [shop("a", 1000), shop("b", 200), shop("small", 10)]}
        results = [
            shop("a", 400),                         # 1000 → 400 급감
            shop("b", 190),                         # 조금 줄어든 건 정상
            shop("small", 3),                       # 지난번이 너무 작으면 비교 안 함
            shop("c", 0, ok=False, error="RuntimeError: 모든 카테고리 수집 실패"),
            shop("d", 0),                           # 성공했는데 0개
        ]

        built = report.build_report(results, {"deleted": 5, "error": None}, START, END, previous)

        self.assertEqual(built["failed_shops"], ["c"])
        self.assertEqual(built["dropped_shops"], ["a"])
        self.assertEqual(built["empty_shops"], ["d"])
        self.assertEqual(built["total_saved"], 593)
        self.assertEqual(built["ok_shops"], 4)
        self.assertTrue(report.needs_attention(built))

        subject = report.subject_line(built)
        self.assertIn("[확인 필요]", subject)
        self.assertIn("11/23", subject)
        self.assertIn("4/5곳", subject)

        text = report.render_text(built)
        self.assertIn("상품 급감: A(a) 1,000개 → 400개", text)
        self.assertIn("수집 실패: C(c)", text)
        self.assertIn("지난번 대비 -607", text)
        self.assertIn("1시간 23분", text)
        # 문제 있는 쇼핑몰이 위로
        self.assertLess(text.index("[실패] C"), text.index("[정상] B"))

        html = report.render_html(built)
        self.assertIn("<td", html)
        self.assertNotIn("<style>", html)

    def test_first_run_and_all_ok(self):
        built = report.build_report([shop("a", 50)], {"deleted": 0, "error": None}, START, END)

        self.assertFalse(report.needs_attention(built))
        self.assertIn("[정상]", report.subject_line(built))
        self.assertNotIn("지난번 대비", report.summary_lines(built)[2])

    def test_cleanup_error_needs_attention(self):
        built = report.build_report([shop("a", 50)], {"deleted": None, "error": "APIError: x"}, START, END)

        self.assertTrue(report.needs_attention(built))
        self.assertIn("정리 단계 실패: APIError: x", report.render_text(built))

    def test_save_and_load_latest(self):
        built = report.build_report([shop("a", 50)], {"deleted": 0, "error": None}, START, END)

        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            path = report.save_report(built, folder)

            self.assertEqual(path.name, "20261123_0400.json")
            self.assertEqual(report.load_previous(folder)["total_saved"], 50)

    def test_load_previous_ignores_broken_file(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / report.LATEST).write_text("{깨짐", encoding="utf-8")
            self.assertIsNone(report.load_previous(Path(folder)))


class MailerTest(unittest.TestCase):

    ENV = {"REPORT_TO": "a@example.com, b@example.com", "SMTP_HOST": "smtp.example.com",
           "SMTP_USER": "bot@example.com", "SMTP_PASSWORD": "pw"}

    def test_skips_without_settings(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            self.assertFalse(mailer.send_mail("s", "t"))

    def test_sends_with_starttls_and_attachment(self):
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.dict("os.environ", self.ENV, clear=True), \
                mock.patch("smtplib.SMTP") as smtp:
            log = Path(folder) / "crawl.log"
            log.write_text("기록", encoding="utf-8")

            self.assertTrue(mailer.send_mail("제목", "본문", "<b>본문</b>", [log]))

            server = smtp.return_value
            server.starttls.assert_called_once()
            server.login.assert_called_once_with("bot@example.com", "pw")
            message = server.send_message.call_args[0][0]

            self.assertEqual(message["To"], "a@example.com, b@example.com")
            self.assertEqual(message["From"], "bot@example.com")
            self.assertEqual([part.get_filename() for part in message.iter_attachments()], ["crawl.log"])

    def test_big_log_is_gzipped(self):
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.dict("os.environ", self.ENV, clear=True):
            log = Path(folder) / "crawl.log"
            log.write_text("가" * mailer.GZIP_OVER, encoding="utf-8")

            message = mailer.build_message(mailer.mail_settings(), "s", "t", attachments=[log])

            self.assertEqual([part.get_filename() for part in message.iter_attachments()], ["crawl.log.gz"])


if __name__ == "__main__":
    unittest.main()
