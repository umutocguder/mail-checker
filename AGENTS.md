# Mail Checker — Project Rules & Architecture

## Overview
Automated macOS Apple Mail inbox cleaner that scans personal email accounts every morning, detects promotional/advertising/newsletter emails, and moves them to Trash while protecting critical messages (banking, OTPs, invoices, job/interview emails, official institutions).

## Strict Isolation Rule
- **NEVER** scan, read, modify, or delete emails from the corporate account (`umut.ocguder@partner.intetra.com.tr`).
- Only personal accounts (`umutocgdr@gmail.com`, `umutocgdr@hotmail.com`, `umutocgdris@gmail.com`, `umutocguder@gmail.com`, `iCloud`) are permitted.

## Language & Code Standards
- 100% English source code, comments, logs, and tests.
- Zero external dependencies; uses Python 3 standard library + macOS `osascript` + `launchd`.
- Include `Created by 11Hopem` header in every source file.

## Commands
- Run tests: `python3 -m unittest discover -s tests`
- Dry run: `python3 src/main.py --dry-run`
- Live cleanup: `python3 src/main.py --apply`
