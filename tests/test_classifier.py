# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Unit tests for Mail Checker classification, corporate isolation, and logging."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.classifier import classify_email
from src.main import append_cleanup_log, run_cleanup
from src.mail_bridge import MailMessage


class TestMailClassifier(unittest.TestCase):
    """Verify promotional detection and strict protection rules."""

    def test_excludes_corporate_account_unconditionally(self) -> None:
        result = classify_email(
            account="umut.ocguder@partner.intetra.com.tr",
            sender="newsletter@promo.com",
            subject="%50 İndirim Fırsatı! Hemen Tıkla",
            body_preview="abonelikten çık",
        )
        self.assertEqual(result.action, "skip_excluded")

    def test_detects_promotional_email_for_deletion(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="kampanya@magaza.com",
            subject="Büyük Kış İndirimi! %40 Fırsatı Kaçırma",
            body_preview="Bu bültenden ayrılmak için abonelikten çık linkine tıklayın.",
        )
        self.assertEqual(result.action, "delete")
        self.assertGreaterEqual(result.score, 2)

    def test_protects_bank_and_otp_emails_even_with_percent_sign(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="bilgi@garanti.com.tr",
            subject="Doğrulama Kodu ve %100 Güvenlik Uyarısı",
            body_preview="Tek kullanımlık şifreniz: 482910",
        )
        self.assertEqual(result.action, "keep")

    def test_protects_job_and_interview_emails(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="hr@alfheim.com.tr",
            subject="Mülakat Daveti ve Özgeçmiş Değerlendirmesi",
            body_preview="Görüşme saati hakkında bilgilendirme.",
        )
        self.assertEqual(result.action, "keep")

    def test_keeps_regular_personal_email(self) -> None:
        result = classify_email(
            account="umutocgdr@hotmail.com",
            sender="arkadas@gmail.com",
            subject="Yarın kahve içelim mi?",
            body_preview="Saat 14:00 uygun mu?",
        )
        self.assertEqual(result.action, "keep")


class TestCleanupWorkflow(unittest.TestCase):
    """Verify dry-run, apply, and JSONL audit logging."""

    def test_dry_run_does_not_trash_messages(self) -> None:
        sample = [
            MailMessage(101, "umutocgdr@gmail.com", "promo@shop.com", "Süper İndirim Kampanya", "unsubscribe"),
            MailMessage(102, "umutocgdr@gmail.com", "info@github.com", "Security alert", "verification code"),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "cleanup.jsonl"
            with (
                patch("src.main.fetch_personal_inbox_messages", return_value=sample),
                patch("src.main.move_messages_to_trash") as mock_trash,
                patch("src.main.LOG_FILE", log_file),
            ):
                scanned, flagged, deleted = run_cleanup(limit=50, apply=False)
                self.assertEqual(scanned, 2)
                self.assertEqual(flagged, 1)
                self.assertEqual(deleted, 0)
                mock_trash.assert_not_called()
                lines = log_file.read_text(encoding="utf-8").strip().splitlines()
                self.assertEqual(len(lines), 1)
                self.assertFalse(json.loads(lines[0])["applied"])

    def test_apply_moves_only_flagged_personal_messages(self) -> None:
        sample = [
            MailMessage(201, "umutocgdr@gmail.com", "newsletter@deals.com", "Flash Deal Discount", "unsubscribe"),
            MailMessage(202, "umutocgdr@gmail.com", "fatura@turkcell.com.tr", "E-Fatura Bilgilendirme", "Faturanız ektedir."),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "cleanup.jsonl"
            with (
                patch("src.main.fetch_personal_inbox_messages", return_value=sample),
                patch("src.main.move_messages_to_trash", return_value=1) as mock_trash,
                patch("src.main.send_macos_notification") as mock_notify,
                patch("src.main.LOG_FILE", log_file),
            ):
                scanned, flagged, deleted = run_cleanup(limit=50, apply=True)
                self.assertEqual(scanned, 2)
                self.assertEqual(flagged, 1)
                self.assertEqual(deleted, 1)
                mock_trash.assert_called_once()
                mock_notify.assert_called_once()


if __name__ == "__main__":
    unittest.main()
