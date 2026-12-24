# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Unit tests for Mail Checker classification, corporate isolation, and logging."""

import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from src.classifier import classify_email
from src.llm_classifier import classify_with_llm
from src.main import append_cleanup_log, run_cleanup, run_cleanup_with_actions
from src.mail_bridge import MailMessage


class TestMailClassifier(unittest.TestCase):
    """Verify promotional detection and strict protection rules."""

    def setUp(self) -> None:
        self._llm_patcher = patch("src.classifier.classify_with_llm", return_value=None)
        self._llm_patcher.start()

    def tearDown(self) -> None:
        self._llm_patcher.stop()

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

    def test_allows_any_new_personal_account(self) -> None:
        result = classify_email(
            account="yeni.kisisel@yahoo.com",
            sender="promo@magaza.com",
            subject="Büyük Kampanya %50 İndirim",
            body_preview="unsubscribe",
        )
        self.assertEqual(result.action, "delete")

    def test_deletes_turkish_and_english_rejection_emails(self) -> None:
        tr_result = classify_email(
            account="umutocgdr@gmail.com",
            sender="hr@company.com",
            subject="Başvurunuz Hakkında",
            body_preview="Değerlendirme sonucunda başvurunuz olumsuz değerlendirilmiştir.",
        )
        en_result = classify_email(
            account="umutocgdr@gmail.com",
            sender="recruiting@techcorp.io",
            subject="Update on your application",
            body_preview="Unfortunately, we will not be moving forward with your candidacy.",
        )
        self.assertEqual(tr_result.action, "delete")
        self.assertEqual(en_result.action, "delete")

    def test_detects_acceptance_and_action_required_emails(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="talent@startup.io",
            subject="Tebrikler! Mülakat Daveti",
            body_preview="Uygun olduğunuz saati seçmek için lütfen onaylayın.",
        )
        self.assertEqual(result.action, "action_required")

    def test_deletes_thank_you_for_applying_emails(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="no-reply@coinbase.com",
            subject="Thank you for applying to Coinbase",
            body_preview="We'll be reviewing your application shortly and will reach out on any next steps.",
        )
        self.assertEqual(result.action, "delete")

    def test_deletes_transient_auth_token_code_emails(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="noreply@service.com",
            subject="Your login code",
            body_preview="Your authentication token code is 103159.",
        )
        self.assertEqual(result.action, "delete")

    def test_deletes_kcs_it_style_rejection_email(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="recruitment@kcsit.pt",
            subject="Application status",
            body_preview="We want to thank you for your interest in joining KCS IT. Unfortunately, the process will not continue for the next phase.",
        )
        self.assertEqual(result.action, "delete")

    def test_deletes_saas_product_promo_from_noreply_email_subdomain(self) -> None:
        result = classify_email(
            account="umutocgdris@gmail.com",
            sender="ChatGPT <noreply@email.openai.com>",
            subject="4 new image styles to try",
            body_preview="Explore new creative styles in ChatGPT.",
        )
        self.assertEqual(result.action, "delete")

    def test_deletes_general_reminder_emails(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="events@meetup.com",
            subject="Hatırlatma: Yarınki etkinlik başlıyor",
            body_preview="Etkinlik saati yaklaşıyor.",
        )
        self.assertEqual(result.action, "delete")

    def test_protects_cargo_and_delivery_emails(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="kargo@trendyol.com",
            subject="Kargonuz yola çıktı",
            body_preview="Teslimat kodunuz aşağıdadır.",
        )
        self.assertEqual(result.action, "keep")

    def test_deletes_app_store_and_testflight_release_emails(self) -> None:
        result = classify_email(
            account="umutocgdr@gmail.com",
            sender="PTT via TestFlight <testflight_no_reply@email.apple.com>",
            subject="HGS 2.0 1.0.9 (15) for iOS is now available to test.",
            body_preview="Open TestFlight to install the new build.",
        )
        self.assertEqual(result.action, "delete")


class TestCleanupWorkflow(unittest.TestCase):
    """Verify dry-run, apply, and JSONL audit logging."""

    def setUp(self) -> None:
        self._llm_patcher = patch("src.classifier.classify_with_llm", return_value=None)
        self._llm_patcher.start()

    def tearDown(self) -> None:
        self._llm_patcher.stop()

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

    def test_action_required_adds_calendar_event_and_deduplicates(self) -> None:
        sample = [
            MailMessage(301, "umutocgdr@gmail.com", "talent@startup.io", "Tebrikler! İş Teklifi", "Lütfen onaylayın."),
            MailMessage(302, "umutocgdr@gmail.com", "hr@company.com", "Başvurunuz Hakkında", "Maalesef olumlu değil, sürecinize devam edemiyoruz."),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = Path(tmpdir) / "cleanup.jsonl"
            action_log = Path(tmpdir) / "action.jsonl"
            with (
                patch("src.main.fetch_personal_inbox_messages", return_value=sample),
                patch("src.main.move_messages_to_trash", return_value=1) as mock_trash,
                patch("src.main.create_calendar_event_for_message", return_value=True) as mock_cal,
                patch("src.main.send_macos_notification") as mock_notify,
                patch("src.main.LOG_FILE", log_file),
                patch("src.main.ACTION_LOG_FILE", action_log),
            ):
                scanned, flagged, deleted, actioned = run_cleanup_with_actions(limit=50, apply=True)
                self.assertEqual((scanned, flagged, deleted, actioned), (2, 1, 1, 1))
                mock_trash.assert_called_once()
                mock_cal.assert_called_once()
                self.assertEqual(mock_notify.call_count, 2)

                # Second run should not duplicate Calendar event for message 301
                _, _, _, actioned_second = run_cleanup_with_actions(limit=50, apply=True)
                self.assertEqual(actioned_second, 0)
                self.assertEqual(mock_cal.call_count, 1)


class TestLLMClassifier(unittest.TestCase):
    """Verify full-context Ollama LLM classification and safe fallbacks."""

    def test_corporate_account_never_calls_llm(self) -> None:
        with patch("src.classifier.classify_with_llm") as mock_llm:
            result = classify_email(
                account="umut.ocguder@partner.intetra.com.tr",
                sender="someone@company.com",
                subject="Internal memo",
                body_preview="Confidential",
            )
            self.assertEqual(result.action, "skip_excluded")
            mock_llm.assert_not_called()

    def test_llm_classification_parses_valid_ollama_json(self) -> None:
        fake_response = json.dumps(
            {
                "response": json.dumps(
                    {
                        "action": "delete",
                        "category": "rejection",
                        "reason": "Candidate was not selected for the next phase.",
                    }
                )
            }
        ).encode("utf-8")

        class _FakeHTTPResp(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        with patch("urllib.request.urlopen", return_value=_FakeHTTPResp(fake_response)):
            decision = classify_with_llm(
                sender="hr@example.com",
                subject="Update",
                body="We decided not to proceed.",
            )
        self.assertEqual(
            decision,
            ("delete", "rejection", "Candidate was not selected for the next phase."),
        )

    def test_llm_returns_none_when_ollama_unreachable(self) -> None:
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            decision = classify_with_llm(
                sender="hr@example.com",
                subject="Update",
                body="Hello",
            )
        self.assertIsNone(decision)


if __name__ == "__main__":
    unittest.main()
