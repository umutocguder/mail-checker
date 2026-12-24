# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Rule-based email classifier for promotional and junk mail detection."""

from dataclasses import dataclass
from typing import List

from src.config import (
    ACTION_REQUIRED_PATTERNS,
    CRITICAL_PROTECTED_KEYWORDS,
    DELETE_SCORE_THRESHOLD,
    PROMO_BODY_PATTERNS,
    PROMO_SENDER_PREFIXES,
    PROMO_SUBJECT_PATTERNS,
    PROTECTED_KEYWORDS,
    PROTECTED_SENDER_DOMAINS,
    REJECTION_PATTERNS,
    REMINDER_PATTERNS,
    TRANSIENT_APP_RELEASE_PATTERNS,
    TRANSIENT_AUTH_CODE_PATTERNS,
    is_excluded_account,
)


from src.llm_classifier import classify_with_llm


@dataclass(frozen=True)
class ClassificationResult:
    """Decision output for a single email message."""

    action: str  # "delete" | "action_required" | "keep" | "skip_excluded"
    score: int
    reasons: List[str]


def classify_email(
    account: str,
    sender: str,
    subject: str,
    body_preview: str = "",
    use_llm: bool = True,
) -> ClassificationResult:
    """Classify an email message into delete, action_required, keep, or skip_excluded."""
    if is_excluded_account(account):
        return ClassificationResult(
            action="skip_excluded",
            score=0,
            reasons=["account_excluded"],
        )

    sender_l = sender.lower()
    subject_l = subject.lower()
    body_l = body_preview.lower()
    combined = f"{subject_l} {body_l}"

    for domain in PROTECTED_SENDER_DOMAINS:
        if domain in sender_l and "testflight" not in sender_l:
            return ClassificationResult(
                action="keep",
                score=-10,
                reasons=[f"protected_sender:{domain}"],
            )

    for keyword in CRITICAL_PROTECTED_KEYWORDS:
        if keyword in combined:
            return ClassificationResult(
                action="keep",
                score=-10,
                reasons=[f"protected_keyword:{keyword}"],
            )

    if use_llm:
        llm_decision = classify_with_llm(sender=sender, subject=subject, body=body_preview)
        if llm_decision is not None:
            action, category, reason = llm_decision
            score = 5 if action == "delete" else (-5 if action == "action_required" else 0)
            return ClassificationResult(
                action=action,
                score=score,
                reasons=[f"llm:{category}:{reason}"],
            )

    auth_code_reasons = [
        f"transient_auth_code:{pattern}"
        for pattern in TRANSIENT_AUTH_CODE_PATTERNS
        if pattern in combined
    ]
    if auth_code_reasons:
        return ClassificationResult(
            action="delete",
            score=5,
            reasons=auth_code_reasons,
        )

    app_release_reasons = [
        f"transient_app_release:{pattern}"
        for pattern in TRANSIENT_APP_RELEASE_PATTERNS
        if pattern in combined
    ]
    if app_release_reasons:
        return ClassificationResult(
            action="delete",
            score=5,
            reasons=app_release_reasons,
        )

    action_reasons = [
        f"action_required:{pattern}"
        for pattern in ACTION_REQUIRED_PATTERNS
        if pattern in combined
    ]
    if action_reasons:
        return ClassificationResult(
            action="action_required",
            score=-5,
            reasons=action_reasons,
        )

    rejection_reasons = [
        f"rejection:{pattern}"
        for pattern in REJECTION_PATTERNS
        if pattern in combined
    ]
    if rejection_reasons:
        return ClassificationResult(
            action="delete",
            score=5,
            reasons=rejection_reasons,
        )

    reminder_reasons = [
        f"reminder:{pattern}"
        for pattern in REMINDER_PATTERNS
        if pattern in combined
    ]
    if reminder_reasons:
        return ClassificationResult(
            action="delete",
            score=5,
            reasons=reminder_reasons,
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
