# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Rule-based email classifier for promotional and junk mail detection."""

from dataclasses import dataclass
from typing import List

from src.config import (
    ALLOWED_PERSONAL_ACCOUNTS,
    DELETE_SCORE_THRESHOLD,
    EXCLUDED_ACCOUNTS,
    PROMO_BODY_PATTERNS,
    PROMO_SENDER_PREFIXES,
    PROMO_SUBJECT_PATTERNS,
    PROTECTED_KEYWORDS,
    PROTECTED_SENDER_DOMAINS,
)


@dataclass(frozen=True)
class ClassificationResult:
    """Decision output for a single email message."""

    action: str  # "delete" | "keep" | "skip_excluded"
    score: int
    reasons: List[str]


def classify_email(
    account: str,
    sender: str,
    subject: str,
    body_preview: str = "",
) -> ClassificationResult:
    """Classify an email message into keep, delete, or skip_excluded."""
    normalized_account = account.strip()
    if normalized_account in EXCLUDED_ACCOUNTS or normalized_account not in ALLOWED_PERSONAL_ACCOUNTS:
        return ClassificationResult(
            action="skip_excluded",
            score=0,
            reasons=["account_not_permitted"],
        )

    sender_l = sender.lower()
    subject_l = subject.lower()
    body_l = body_preview.lower()
    combined = f"{subject_l} {body_l}"

    for domain in PROTECTED_SENDER_DOMAINS:
        if domain in sender_l:
            return ClassificationResult(
                action="keep",
                score=-10,
                reasons=[f"protected_sender:{domain}"],
            )

    for keyword in PROTECTED_KEYWORDS:
        if keyword in combined:
            return ClassificationResult(
                action="keep",
                score=-10,
                reasons=[f"protected_keyword:{keyword}"],
            )

    score = 0
    reasons: List[str] = []

    for prefix in PROMO_SENDER_PREFIXES:
        if prefix in sender_l:
            score += 2
            reasons.append(f"promo_sender:{prefix}")

    for pattern, weight in PROMO_SUBJECT_PATTERNS:
        if pattern in subject_l:
            score += weight
            reasons.append(f"promo_subject:{pattern}")

    for pattern, weight in PROMO_BODY_PATTERNS:
        if pattern in body_l:
            score += weight
            reasons.append(f"promo_body:{pattern}")

    if score >= DELETE_SCORE_THRESHOLD:
        return ClassificationResult(action="delete", score=score, reasons=reasons)

    return ClassificationResult(action="keep", score=score, reasons=reasons or ["no_promo_signal"])
