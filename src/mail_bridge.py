# Created by 11Hopem
# Copyright (c) 2026 11Hopem. All rights reserved.
# Licensed under 11Hopem Proprietary License.

"""Apple Mail AppleScript bridge for scanning and trashing personal emails."""

import subprocess
from dataclasses import dataclass
from typing import Iterable, List

from src.config import EXCLUDED_ACCOUNTS, is_excluded_account

FIELD_SEP = "\x1f"
RECORD_SEP = "\x1e"


def _escape_applescript(text: str) -> str:
    """Escape backslashes, quotes, and newlines for safe AppleScript string literals."""
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", " ")
        .replace("\n", " ")
    )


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
    """Sync Mail.app and fetch up to `limit` messages per personal account's inbox and junk folders."""
    safe_limit = max(1, min(limit, 500))
    excluded_list = ", ".join(f'"{acc}"' for acc in sorted(EXCLUDED_ACCOUNTS))

    script = f'''
    set fSep to ASCII character 31
    set rSep to ASCII character 30
    set excludedAccounts to {{{excluded_list}}}
    set targetMailboxes to {{"INBOX", "Inbox", "Gelen Kutusu", "Gereksiz E-posta", "Junk", "Spam"}}
    tell application "Mail"
        repeat with acc in every account
            set accName to name of acc
            if excludedAccounts does not contain accName and accName does not contain "intetra" then
                try
                    check for new mail for acc
                end try
            end if
        end repeat
        delay 4
        set outText to ""
        repeat with acc in every account
            set accName to name of acc
            if excludedAccounts does not contain accName and accName does not contain "intetra" then
                repeat with mb in every mailbox of acc
                    set mbName to name of mb
                    if targetMailboxes contains mbName then
                        try
                            set totalCount to count of messages of mb
                            if totalCount > 0 then
                                set maxCheck to totalCount
                                if maxCheck > {safe_limit} then set maxCheck to {safe_limit}
                                repeat with i from 1 to maxCheck
                                    try
                                        set m to message i of mb
                                        set msgId to (id of m) as text
                                        set msgSender to (sender of m) as text
                                        set msgSubject to (subject of m) as text
                                        set msgBody to ""
                                        try
                                            set rawContent to (content of m) as text
                                            if (length of rawContent) > 6000 then
                                                set msgBody to text 1 thru 6000 of rawContent
                                            else
                                                set msgBody to rawContent
                                            end if
                                        end try
                                        set outText to outText & msgId & fSep & accName & fSep & msgSender & fSep & msgSubject & fSep & msgBody & rSep
                                    end try
                                end repeat
                            end if
                        end try
                    end if
                end repeat
            end if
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
        if is_excluded_account(account):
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
    safe_ids = [msg.message_id for msg in messages if not is_excluded_account(msg.account)]

    if not safe_ids:
        return 0

    id_list = ", ".join(str(mid) for mid in safe_ids)
    excluded_list = ", ".join(f'"{acc}"' for acc in sorted(EXCLUDED_ACCOUNTS))

    script = f'''
    set targetIds to {{{id_list}}}
    set excludedAccounts to {{{excluded_list}}}
    set targetMailboxes to {{"INBOX", "Inbox", "Gelen Kutusu", "Gereksiz E-posta", "Junk", "Spam"}}
    set deletedCount to 0
    tell application "Mail"
        repeat with acc in every account
            set accName to name of acc
            if excludedAccounts does not contain accName and accName does not contain "intetra" then
                repeat with mb in every mailbox of acc
                    if targetMailboxes contains (name of mb) then
                        repeat with targetId in targetIds
                            try
                                set matched to (every message of mb whose id is (targetId as integer))
                                repeat with m in matched
                                    delete m
                                    set deletedCount to deletedCount + 1
                                end repeat
                            end try
                        end repeat
                    end if
                end repeat
            end if
        end repeat
        return deletedCount as text
    end tell
    '''

    output = _run_osascript(script)
    try:
        return int(output)
    except ValueError:
        return 0


def create_calendar_event_for_message(
    msg: MailMessage,
    reasons: Iterable[str],
    offset_minutes: int = 15,
) -> bool:
    """Create a 15-minute Calendar.app event for an action-required email."""
    if is_excluded_account(msg.account):
        return False

    summary = _escape_applescript(f"[Mail Action] {msg.subject[:120]}")
    reason_text = ", ".join(reasons)
    description = _escape_applescript(
        f"Account: {msg.account} | From: {msg.sender} | Reason: {reason_text} | Preview: {msg.body_preview[:300]}"
    )
    safe_offset = max(1, int(offset_minutes))

    script = f'''
    tell application "Calendar"
        set targetCal to missing value
        repeat with calName in {{"Takvim", "Calendar", "umutocgdris@gmail.com"}}
            try
                set c to first calendar whose name is (calName as text) and writable is true
                set targetCal to c
                exit repeat
            end try
        end repeat
        if targetCal is missing value then
            set targetCal to first calendar whose writable is true
        end if
        set startDate to (current date) + ({safe_offset} * minutes)
        set endDate to startDate + (15 * minutes)
        tell targetCal
            make new event with properties {{summary:"{summary}", description:"{description}", start date:startDate, end date:endDate}}
        end tell
    end tell
    '''
    try:
        _run_osascript(script)
        return True
    except subprocess.SubprocessError:
        return False


def send_macos_notification(title: str, message: str) -> None:
    """Display a non-blocking macOS notification banner."""
    safe_title = _escape_applescript(title)
    safe_msg = _escape_applescript(message)
    try:
        _run_osascript(f'display notification "{safe_msg}" with title "{safe_title}"')
    except subprocess.SubprocessError:
        pass
