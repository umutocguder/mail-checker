# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Semantic email classifier backed by local Ollama LLM."""

import json
import os
import urllib.error
import urllib.request
from typing import Optional, Tuple

OLLAMA_BASE_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
DEFAULT_OLLAMA_MODEL = os.environ.get("MAIL_CHECKER_LLM_MODEL", "gemma4:26b")

_SYSTEM_PROMPT = """You are an email triage assistant for a software engineer's personal inbox.
Read the ENTIRE email (sender, subject, and full body) carefully and understand its true context and intent.
Do NOT match on single isolated words — evaluate the full meaning of the message.

Return ONLY valid JSON with this exact schema:
{"action": "delete" | "action_required" | "keep", "category": "<short_tag>", "reason": "<brief explanation>"}

Classification rules:
1. "delete" — choose ONLY when you are confident the email is one of:
   - Promotional, advertising, marketing, newsletter, or SaaS/AI product feature announcements (e.g. ChatGPT new features, store discounts, campaigns).
   - Job application rejection (any phrasing in Turkish or English telling the candidate they will not move forward).
   - "Thank you for applying" / "Application received" confirmation emails that require NO action from the user.
   - Short-lived one-time authentication / verification / OTP / login token codes (e.g. "Your authentication token code is 103159", "tek kullanımlık şifre").
   - App Store / TestFlight / CI new build or version release notifications (e.g. "is now available to test", "TestFlight", "yeni sürüm çıktı", "build ready for distribution").
   - General reminder emails (webinar, event, calendar, newsletter reminders) that are NOT critical invoices, legal notices, or job interviews.
2. "action_required" — choose when the email genuinely requires the user's concrete action or is a positive career milestone:
   - Job offer, acceptance, congratulations, interview invitation, scheduling a call, or an assessment/form/survey/contract the user must complete.
3. "keep" — choose when:
   - It is personal correspondence from a real person or recruiter discussing an active opportunity.
   - It is a bank notice, invoice, receipt, tax/gov/legal notice, shipping/cargo/delivery update, password reset, or security alert.
   - You are unsure, the context is ambiguous, or the email might be useful to the user. WHEN IN DOUBT, ALWAYS CHOOSE "keep"."""


def classify_with_llm(
    sender: str,
    subject: str,
    body: str,
    model: str = DEFAULT_OLLAMA_MODEL,
    timeout: int = 45,
) -> Optional[Tuple[str, str, str]]:
    """Classify an email using local Ollama. Returns (action, category, reason) or None on failure."""
    prompt = (
        f"{_SYSTEM_PROMPT}\n\n"
        f"Sender: {sender}\n"
        f"Subject: {subject}\n"
        f"Body:\n{body[:6000]}"
    )

    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "format": "json",
            "think": False,
            "stream": False,
            "options": {"temperature": 0, "num_predict": 160},
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        f"{OLLAMA_BASE_URL}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None

    response_text = raw.get("response", "")
    if not isinstance(response_text, str) or not response_text.strip():
        return None

    try:
        parsed = json.loads(response_text)
    except json.JSONDecodeError:
        return None

    action = parsed.get("action")
    if action not in ("delete", "action_required", "keep"):
        return None

    category = str(parsed.get("category", "semantic")).strip() or "semantic"
    reason = str(parsed.get("reason", "")).strip() or "llm_classified"
    return action, category, reason
