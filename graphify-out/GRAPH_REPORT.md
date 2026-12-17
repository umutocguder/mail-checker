# Graph Report - mail-checker  (2026-12-12)

## Corpus Check
- 12 files · ~3,950 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 3)

## Summary
- 124 nodes · 207 edges · 11 communities (5 shown, 6 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6b74b254`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_classifier.py
- main.py
- steps
- mail_bridge.py
- classify_email
- Mail Checker — Project Rules & Architecture
- Mail Checker — Otonom Sabah E-Posta Temizleyici
- WORKLOG — Mail Checker
- TestCleanupWorkflow

## God Nodes (most connected - your core abstractions)
1. `classify_email()` - 22 edges
2. `TestMailClassifier` - 17 edges
3. `run_cleanup_with_actions()` - 15 edges
4. `MailMessage` - 14 edges
5. `is_excluded_account()` - 9 edges
6. `classify_with_llm()` - 8 edges
7. `_run_osascript()` - 8 edges
8. `append_cleanup_log()` - 8 edges
9. `TestCleanupWorkflow` - 8 edges
10. `fetch_personal_inbox_messages()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `TestCleanupWorkflow` --uses--> `MailMessage`  [INFERRED]
  tests/test_classifier.py → src/mail_bridge.py
- `run_cleanup_with_actions()` --uses--> `ClassificationResult`  [INFERRED]
  src/main.py → src/classifier.py
- `append_cleanup_log()` --uses--> `MailMessage`  [INFERRED]
  src/main.py → src/mail_bridge.py
- `append_cleanup_log()` --uses--> `ClassificationResult`  [INFERRED]
  src/main.py → src/classifier.py
- `classify_email()` --calls--> `is_excluded_account()`  [EXTRACTED]
  src/classifier.py → src/config.py

## Import Cycles
- None detected.

## Communities (11 total, 6 thin omitted)

### Community 1 - "main.py"
Cohesion: 0.16
Nodes (4): ClassificationResult, append_cleanup_log(), load_processed_action_ids(), main()

### Community 2 - "steps"
Cohesion: 0.13
Nodes (14): jobs, test, name, on, pull_request, push, branches, branches (+6 more)

### Community 3 - "mail_bridge.py"
Cohesion: 0.16
Nodes (10): is_excluded_account(), create_reminder_for_message(), _escape_applescript(), fetch_personal_inbox_messages(), flag_messages_in_mail(), MailMessage, move_messages_to_trash(), _run_osascript() (+2 more)

### Community 5 - "Mail Checker — Project Rules & Architecture"
Cohesion: 0.33
Nodes (5): Commands, Language & Code Standards, Mail Checker — Project Rules & Architecture, Overview, Strict Isolation Rule

### Community 6 - "Mail Checker — Otonom Sabah E-Posta Temizleyici"
Cohesion: 0.33
Nodes (5): Amaç ve Kapsam, Güvenlik ve Kurumsal İzolasyon, Komutlar, Mail Checker — Otonom Sabah E-Posta Temizleyici, Proje Künyesi

## Knowledge Gaps
- **6 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `classify_email()` connect `classify_email` to `test_classifier.py`, `main.py`, `mail_bridge.py`?**
  _High betweenness centrality (0.143) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `run_cleanup_with_actions()` (e.g. with `ClassificationResult` and `MailMessage`) actually correct?**
  _`run_cleanup_with_actions()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_classifier.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10869565217391304 - nodes in this community are weakly interconnected._
- **Why does `run_cleanup_with_actions()` connect `mail_bridge.py` to `test_classifier.py`, `main.py`, `TestCleanupWorkflow`, `classify_email`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `MailMessage` (e.g. with `append_cleanup_log()` and `run_cleanup_with_actions()`) actually correct?**
  _`MailMessage` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `steps` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `TestMailClassifier` connect `classify_email` to `test_classifier.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._