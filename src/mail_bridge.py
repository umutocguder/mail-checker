# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Apple Mail AppleScript bridge for scanning and trashing personal emails."""

import subprocess
from dataclasses import dataclass
from typing import Iterable, List

from src.config import ALLOWED_PERSONAL_ACCOUNTS, EXCLUDED_ACCOUNTS

FIELD_SEP = "\x1f"
RECORD_SEP = "\x1e"


@dataclass(frozen=True)
class MailMessage:
    """Lightweight representation of an inbox message."""

    message_id: int
    account: str
    sender: str
    subject: str
    body_preview: str


def _run_osascript(script: str) -> str:
    """Execute an AppleScript snippet and return stdout."""
    proc = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def fetch_personal_inbox_messages(limit: int = 100) -> List[MailMessage]:
    """Fetch up to `limit` messages from Mail.app inbox excluding corporate accounts."""
    safe_limit = max(1, min(limit, 500))
    excluded_list = ", ".join(f'"{acc}"' for acc in sorted(EXCLUDED_ACCOUNTS))

    script = f'''
    set fSep to ASCII character 31
    set rSep to ASCII character 30
    set excludedAccounts to {{{excluded_list}}}
    tell application "Mail"
        set totalCount to count of messages of inbox
        if totalCount is 0 then return ""
        set maxCheck to totalCount
        if maxCheck > {safe_limit} then set maxCheck to {safe_limit}
        set outText to ""
        repeat with i from 1 to maxCheck
            try
                set m to message i of inbox
                set accName to name of account of mailbox of m
                if excludedAccounts does not contain accName then
                    set msgId to (id of m) as text
                    set msgSender to (sender of m) as text
                    set msgSubject to (subject of m) as text
                    set msgBody to ""
                    try
                        set rawContent to (content of m) as text
                        if (length of rawContent) > 400 then
                            set msgBody to text 1 thru 400 of rawContent
                        else
                            set msgBody to rawContent
                        end if
                    end try
                    set outText to outText & msgId & fSep & accName & fSep & msgSender & fSep & msgSubject & fSep & msgBody & rSep
                end if
            end try
        end repeat
        return outText
    end tell
    '''

    raw = _run_osascript(script)
    if not raw:
        return []

    messages: List[MailMessage] = []
    for record in raw.split(RECORD_SEP):
        if not record.strip():
            continue
        parts = record.split(FIELD_SEP)
        if len(parts) < 4:
            continue
        try:
            msg_id = int(parts[0].strip())
        except ValueError:
            continue
        account = parts[1].strip()
        if account in EXCLUDED_ACCOUNTS or account not in ALLOWED_PERSONAL_ACCOUNTS:
            continue
        sender = parts[2].strip()
        subject = parts[3].strip()
        body_preview = parts[4].strip() if len(parts) > 4 else ""
        messages.append(
            MailMessage(
                message_id=msg_id,
                account=account,
                sender=sender,
                subject=subject,
                body_preview=body_preview,
            )
        )

    return messages


def move_messages_to_trash(messages: Iterable[MailMessage]) -> int:
    """Move selected personal messages to Mail.app Trash."""
    safe_ids: List[int] = []
    for msg in messages:
        if msg.account in EXCLUDED_ACCOUNTS or msg.account not in ALLOWED_PERSONAL_ACCOUNTS:
            continue
        safe_ids.append(msg.message_id)

    if not safe_ids:
        return 0

    id_list = ", ".join(str(mid) for mid in safe_ids)
    excluded_list = ", ".join(f'"{acc}"' for acc in sorted(EXCLUDED_ACCOUNTS))

    script = f'''
    set targetIds to {{{id_list}}}
    set excludedAccounts to {{{excluded_list}}}
    set deletedCount to 0
    tell application "Mail"
        repeat with targetId in targetIds
            try
                set matched to (every message of inbox whose id is (targetId as integer))
                repeat with m in matched
                    set accName to name of account of mailbox of m
                    if excludedAccounts does not contain accName then
                        delete m
                        set deletedCount to deletedCount + 1
                    end if
                end repeat
            end try
        end repeat
        return deletedCount as text
    end tell
    '''

    output = _run_osascript(script)
    try:
        return int(output)
    except ValueError:
        return 0


def send_macos_notification(title: str, message: str) -> None:
    """Display a non-blocking macOS notification banner."""
    safe_title = title.replace('"', "'")
    safe_msg = message.replace('"', "'")
    try:
        _run_osascript(f'display notification "{safe_msg}" with title "{safe_title}"')
    except subprocess.SubprocessError:
        pass
