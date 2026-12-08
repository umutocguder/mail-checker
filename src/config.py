# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Configuration constants for the Mail Checker bot."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "logs" / "cleanup_history.jsonl"

# Corporate accounts that must NEVER be touched
EXCLUDED_ACCOUNTS = {
    "umut.ocguder@partner.intetra.com.tr",
}

# Personal accounts permitted for automated cleanup
ALLOWED_PERSONAL_ACCOUNTS = {
    "umutocgdr@gmail.com",
    "umutocgdr@hotmail.com",
    "umutocgdris@gmail.com",
    "umutocguder@gmail.com",
    "iCloud",
}

# Protected keywords: any match prevents deletion immediately
PROTECTED_KEYWORDS = (
    "doğrulama kodu",
    "verification code",
    "tek kullanımlık",
    "one-time password",
    "otp",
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
    "mülakat",
    "interview",
    "iş teklifi",
    "job offer",
    "özgeçmiş",
    "başvurunuz",
    "kargo",
    "teslimat",
    "mahkeme",
    "uyap",
    "e-devlet",
    "vergi",
    "randevu",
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
