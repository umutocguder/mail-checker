# Mail Checker — Project Rules & Architecture

## Overview
Automated macOS Apple Mail inbox cleaner that scans personal email accounts every morning, detects promotional/advertising/newsletter emails, and moves them to Trash while protecting critical messages (banking, OTPs, invoices, job/interview emails, official institutions).

## Language & Code Standards
- Zero external dependencies; uses Python 3 standard library + macOS `osascript` + `launchd`.
- Include `Created by 11Hopem` header in every source file.

## Commands
- Run tests: `python3 -m unittest discover -s tests`
- Dry run: `python3 src/main.py --dry-run`
- Live cleanup: `python3 src/main.py --apply`

## Strict Isolation Rule
- **NEVER** scan, read, modify, or delete emails from the corporate account (`umut.ocguder@partner.intetra.com.tr`) or any `intetra.com.tr` account.
- All other personal accounts connected in Apple `Mail.app` are permitted and scanned automatically.

## Shared rules
Language, tests, signature, branches, commits, publishing and security follow the shared rules: read `/Users/umut/AGENTS.md` first.
Work on `dev`; `master` is only for shipped versions: `/Users/umut/ai-context/kurallar/git-ve-yayin.md`.
