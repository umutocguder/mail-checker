# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Configuration constants for the Mail Checker bot."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "logs" / "cleanup_history.jsonl"
ACTION_LOG_FILE = BASE_DIR / "logs" / "action_history.jsonl"

# Corporate accounts and domains that must NEVER be touched
EXCLUDED_ACCOUNTS = {
    "umut.ocguder@partner.intetra.com.tr",
}

EXCLUDED_ACCOUNT_DOMAINS = (
    "intetra.com.tr",
    "partner.intetra.com.tr",
)


def is_excluded_account(account: str) -> bool:
    """Return True if the account is corporate, empty, or otherwise excluded."""
    normalized = account.strip().lower()
    if not normalized:
        return True
    if normalized in {acc.lower() for acc in EXCLUDED_ACCOUNTS}:
        return True
    return any(domain in normalized for domain in EXCLUDED_ACCOUNT_DOMAINS)


# Critical security alerts, financial, shipping, and official keywords (never deleted)
CRITICAL_PROTECTED_KEYWORDS = (
    "şifre sıfırlama",
    "password reset",
    "güvenlik uyarısı",
    "security alert",
    "fatura",
    "e-fatura",
    "e-arşiv",
    "dekont",
    "ekstre",
    "makbuz",
    "invoice",
    "receipt",
    "kargo",
    "teslimat",
    "mahkeme",
    "uyap",
    "e-devlet",
    "vergi",
)

# App Store / TestFlight build & version release notifications (moved to Trash)
TRANSIENT_APP_RELEASE_PATTERNS = (
    "is now available to test",
    "available to test",
    "testflight",
    "new version available",
    "ready for distribution",
    "ready for sale",
    "processing complete",
    "yeni sürüm",
    "yayına girdi",
)

# Short-lived OTP / authentication token code emails (moved to Trash)
TRANSIENT_AUTH_CODE_PATTERNS = (
    "authentication token code",
    "authentication code",
    "token code",
    "verification code",
    "doğrulama kodu",
    "onay kodu",
    "giriş kodu",
    "login code",
    "tek kullanımlık",
    "tek seferlik",
    "one-time password",
    "one-time code",
    "security code",
    "passcode",
    "otp",
)

# General reminder emails (moved to Trash unless critical/action-required)
REMINDER_PATTERNS = (
    "hatırlatma",
    "hatirlama",
    "hatırlatıcı",
    "anımsatıcı",
    "reminder",
    "friendly reminder",
    "gentle reminder",
)

# General personal/job keywords protected from promotional deletion (checked after rejection/receipt)
PROTECTED_KEYWORDS = (
    "mülakat",
    "interview",
    "iş teklifi",
    "job offer",
    "randevu",
)

# Acceptance and action-required signals (flagged and notified)
ACTION_REQUIRED_PATTERNS = (
    "tebrikler",
    "kabul edildiniz",
    "olumlu değerlendiril",
    "olumlu sonuçlan",
    "iş teklifi",
    "job offer",
    "offer letter",
    "mülakat daveti",
    "interview invitation",
    "schedule an interview",
    "book a call",
    "select a time",
    "case study",
    "teknik değerlendirme",
    "technical assessment",
    "coding challenge",
    "complete your",
    "finalize your submission",
    "complete the assessment",
    "qa form",
    "anket",
    "aksiyon gerekli",
    "action required",
    "yanıt bekleniyor",
    "onayınız bekleniyor",
    "imza bekliyor",
    "confirm your attendance",
    "please confirm",
    "lütfen onaylayın",
    "randevu onayı",
)

# Rejection or application-receipt ("thank you for applying") signals (moved to Trash)
REJECTION_PATTERNS = (
    "olumsuz değerlendiril",
    "olumsuz sonuçlan",
    "olumsuz karar",
    "maalesef olumlu",
    "sürecinize devam edemiyoruz",
    "devam edemeyeceğimizi",
    "uygun görülmemiştir",
    "başka bir aday",
    "diğer adaylarla",
    "başvurunuz reddedil",
    "reddedilmiştir",
    "unfortunately, we will not",
    "unfortunately we will not",
    "unfortunately, we are unable",
    "unfortunately we are unable",
    "unfortunately, we have decided",
    "unfortunately we have decided",
    "unfortunately, your application",
    "unfortunately your application",
    "unfortunately, the process will not continue",
    "the process will not continue",
    "process will not continue",
    "we regret to inform",
    "not moving forward",
    "not move forward",
    "not be moving forward",
    "decided not to proceed",
    "other candidates",
    "more closely match",
    "position has been filled",
    "application was unsuccessful",
    "not selected",
    "thank you for applying",
    "thanks for applying",
    "thank you for your application",
    "thank you for your interest",
    "thank you for showing interest",
    "thanks for your interest",
    "we received your application",
    "application has been received",
    "application received",
    "başvurunuz alındı",
    "başvurunuz tarafımıza ulaşmıştır",
    "başvurunuz için teşekkür",
    "ilginiz için teşekkür",
)

PROTECTED_SENDER_DOMAINS = (
    ".gov.tr",
    ".edu.tr",
    "garanti",
    "isbank",
    "ziraat",
    "enpara",
    "yapikredi",
    "akbank",
    "qnbfinansbank",
    "vakifbank",
    "halkbank",
    "turkiye.gov.tr",
    "github.com",
    "apple.com",
    "google.com",
    "alfheim.com.tr",
)

# Promotional / advertising / newsletter signals with weights
PROMO_SUBJECT_PATTERNS = (
    ("indirim", 2),
    ("kampanya", 2),
    ("fırsat", 2),
    ("firsati", 2),
    ("bülten", 2),
    ("bulten", 2),
    ("newsletter", 2),
    ("promosyon", 2),
    ("tanıtım", 2),
    ("tanitim", 2),
    ("reklam", 2),
    ("kupon", 2),
    ("çekiliş", 2),
    ("hediye çeki", 2),
    ("özel teklif", 2),
    ("sana özel", 2),
    ("son gün", 1),
    ("kaçırma", 2),
    ("kacirma", 2),
    ("black friday", 2),
    ("süper fiyat", 2),
    ("sepette", 1),
    ("discount", 2),
    ("promo", 2),
    ("sale", 1),
    ("limited offer", 2),
    ("flash deal", 2),
    ("unsubscribe", 2),
    ("abonelikten çık", 2),
    ("%", 1),
)

PROMO_SENDER_PREFIXES = (
    "newsletter@",
    "marketing@",
    "promo@",
    "kampanya@",
    "bulten@",
    "reklam@",
    "haber@",
    "duyuru@",
    "campaigns@",
    "offers@",
    "deals@",
    "info@mail.",
    "noreply@news.",
    "noreply@email.",
    "noreply@mail.",
    "noreply@updates.",
    "hello@email.",
    "team@email.",
)

PROMO_BODY_PATTERNS = (
    ("unsubscribe", 2),
    ("abonelikten çık", 2),
    ("bültenden ayrıl", 2),
    ("üyelikten çık", 2),
    ("reklam iletisi", 2),
    ("ticari elektronik ileti", 2),
    ("kampanya koşulları", 2),
    ("sepette ek indirim", 2),
)

DELETE_SCORE_THRESHOLD = 2
