# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.
# Hello from Mail Checker!

"""Main CLI entrypoint for the Mail Checker bot."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Tuple

from src.classifier import ClassificationResult, classify_email
from src.config import LOG_FILE
from src.mail_bridge import (
    MailMessage,
    fetch_personal_inbox_messages,
    move_messages_to_trash,
    send_macos_notification,
)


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


def run_cleanup(limit: int = 100, apply: bool = False) -> Tuple[int, int, int]:
    """Scan inbox messages, classify them, and optionally move promos to Trash."""
    messages = fetch_personal_inbox_messages(limit=limit)
    to_delete: List[Tuple[MailMessage, ClassificationResult]] = []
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
        else:
            kept_count += 1

    deleted_count = 0
    if apply and to_delete:
        deleted_count = move_messages_to_trash([item[0] for item in to_delete])

    for msg, result in to_delete:
        append_cleanup_log(LOG_FILE, msg, result, applied=apply)

    if apply and deleted_count > 0:
        send_macos_notification(
            "Mail Checker",
            f"Moved {deleted_count} promotional emails to Trash ({kept_count} kept).",
        )

    return len(messages), len(to_delete), deleted_count


def main() -> None:
    """Parse CLI arguments and run the mail checker."""
    parser = argparse.ArgumentParser(description="Mail Checker — Automated personal inbox cleaner")
    parser.add_argument("--limit", type=int, default=100, help="Maximum inbox messages to scan")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Classify and log without deleting")
    mode.add_argument("--apply", action="store_true", help="Move detected promo/junk mails to Trash")
    args = parser.parse_args()

    apply_mode = bool(args.apply)
    scanned, flagged, deleted = run_cleanup(limit=args.limit, apply=apply_mode)
    mode_label = "APPLY" if apply_mode else "DRY-RUN"
    print(f"[{mode_label}] Scanned={scanned} Flagged={flagged} Trashed={deleted}")


if __name__ == "__main__":
    main()
