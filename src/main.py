# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.
# Hello from Mail Checker!

"""Main CLI entrypoint for the Mail Checker bot."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Set, Tuple

from src.classifier import ClassificationResult, classify_email
from src.config import ACTION_LOG_FILE, LOG_FILE
from src.mail_bridge import (
    MailMessage,
    create_calendar_event_for_message,
    fetch_personal_inbox_messages,
    move_messages_to_trash,
    send_macos_notification,
)


def load_processed_action_ids(log_path: Path) -> Set[int]:
    """Load message IDs that already had automated actions applied."""
    if not log_path.exists():
        return set()

    processed: Set[int] = set()
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if entry.get("applied") is True and isinstance(entry.get("message_id"), int):
                processed.add(entry["message_id"])
    return processed


def append_cleanup_log(
    log_path: Path,
    msg: MailMessage,
    result: ClassificationResult,
    applied: bool,
) -> None:
    """Append a structured audit line to the local JSONL cleanup log."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "account": msg.account,
        "message_id": msg.message_id,
        "sender": msg.sender,
        "subject": msg.subject,
        "action": result.action,
        "score": result.score,
        "reasons": result.reasons,
        "applied": applied,
    }
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def run_cleanup_with_actions(limit: int = 100, apply: bool = False) -> Tuple[int, int, int, int]:
    """Scan inbox messages, trash promos/rejections, and act on acceptance/action emails."""
    messages = fetch_personal_inbox_messages(limit=limit)
    to_delete: List[Tuple[MailMessage, ClassificationResult]] = []
    to_action: List[Tuple[MailMessage, ClassificationResult]] = []
    kept_count = 0

    for msg in messages:
        result = classify_email(
            account=msg.account,
            sender=msg.sender,
            subject=msg.subject,
            body_preview=msg.body_preview,
        )
        if result.action == "delete":
            to_delete.append((msg, result))
        elif result.action == "action_required":
            to_action.append((msg, result))
        else:
            kept_count += 1

    deleted_count = 0
    if apply and to_delete:
        deleted_count = move_messages_to_trash([item[0] for item in to_delete])

    for msg, result in to_delete:
        append_cleanup_log(LOG_FILE, msg, result, applied=apply)

    processed_action_ids = load_processed_action_ids(ACTION_LOG_FILE)
    pending_actions = [
        (msg, result) for msg, result in to_action if msg.message_id not in processed_action_ids
    ]

    actioned_count = 0
    if apply and pending_actions:
        for idx, (msg, result) in enumerate(pending_actions):
            if create_calendar_event_for_message(msg, result.reasons, offset_minutes=15 * (idx + 1)):
                append_cleanup_log(ACTION_LOG_FILE, msg, result, applied=True)
                actioned_count += 1
    elif not apply:
        for msg, result in pending_actions:
            append_cleanup_log(ACTION_LOG_FILE, msg, result, applied=False)

    if apply and deleted_count > 0:
        send_macos_notification(
            "Mail Checker",
            f"Moved {deleted_count} emails to Trash ({kept_count} kept).",
        )

    if apply and actioned_count > 0:
        send_macos_notification(
            "Mail Checker — Action Required",
            f"Added 15-min Calendar event(s) for {actioned_count} action-required email(s).",
        )

    return len(messages), len(to_delete), deleted_count, actioned_count


def run_cleanup(limit: int = 100, apply: bool = False) -> Tuple[int, int, int]:
    """Backward-compatible wrapper returning (scanned, flagged_for_delete, deleted)."""
    scanned, flagged, deleted, _ = run_cleanup_with_actions(limit=limit, apply=apply)
    return scanned, flagged, deleted


def main() -> None:
    """Parse CLI arguments and run the mail checker."""
    parser = argparse.ArgumentParser(description="Mail Checker — Automated personal inbox cleaner")
    parser.add_argument("--limit", type=int, default=100, help="Maximum inbox messages to scan")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Classify and log without deleting")
    mode.add_argument("--apply", action="store_true", help="Move detected promo/rejection mails to Trash and act on action-required mails")
    args = parser.parse_args()

    apply_mode = bool(args.apply)
    scanned, flagged, deleted, actioned = run_cleanup_with_actions(limit=args.limit, apply=apply_mode)
    mode_label = "APPLY" if apply_mode else "DRY-RUN"
    print(f"[{mode_label}] Scanned={scanned} Flagged={flagged} Trashed={deleted} Actioned={actioned}")


if __name__ == "__main__":
    main()
