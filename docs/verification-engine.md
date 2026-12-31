# Verification engine (Phase 2)

## Purpose

`tools/verify_tool.py` is a minimal, local-first deterministic verification
engine for the Islamic Content Creator Toolkit. It checks that:

- every source record is complete and uses allowed values,
- every `[SRC:source_id]` placeholder in a draft resolves to a source record,
- every referenced source is in `verified` state,
- the draft documents its `draft_id` and carries the not-a-fatwa disclaimer,
- the verification ledger has the required columns,
- a human approval (reviewer, review date, evidence) is recorded for the draft,
- no later ledger row overrides that approval (last-row-wins).

If any check fails, the result is **DO NOT PUBLISH** (exit code 1).

## What the engine does NOT do

It does not verify religious truth, authenticity, translation accuracy, Hadith
grading, or scholarly claims. It does not connect to the network, write to its
inputs, or publish or export anything. Final religious judgment rests with
qualified human reviewers.

## Inputs

All paths are local files. Nothing is uploaded.

| Option | Meaning |
|---|---|
| `--sources` | CSV of source records (16 columns from policies/source-policy.md) |
| `--draft` | Content draft markdown containing `[SRC:source_id]` placeholders |
| `--ledger` | Verification ledger CSV (13 columns) |
| `--draft-id` | Draft identifier; must also appear in the draft text |

## Exit codes

| Code | Meaning |
|---|---|
| 0 | All checks passed (records and human approval present) |
| 1 | DO NOT PUBLISH — any check failed, input missing, or no human approval |
| 2 | Command-line usage error |

## Checks

| Code | Check |
|---|---|
| SRC-01 | Source CSV present and readable with required columns |
| SRC-02 | Every source_id non-empty and unique |
| SRC-03 | Required source fields non-empty (arabic_text_ref required for quran) |
| SRC-04 | source_type and verification_status use allowed values |
| SRC-05 | retrieved_at and reviewed_at are valid ISO dates (YYYY-MM-DD) |
| SRC-06 | url acceptable and content_hash non-empty |
| DRAFT-07 | Every [SRC:id] token well-formed |
| DRAFT-08 | Every referenced source id exists in source records |
| DRAFT-09 | Every referenced source is in verified state |
| DRAFT-10 | Draft documents draft_id and carries the not-a-fatwa disclaimer |
| LEDGER-11 | Ledger CSV present with all required columns |
| APPROVAL-12 | Human approval: last draft_review is verified/pass with checker, date, reviewer, review date, evidence |
| APPROVAL-13 | No later ledger row overrides the approval (last-row-wins) |

## Running (Windows PowerShell)

### Demo — expects ALL CHECKS PASSED (exit 0)

The demo uses synthetic TEST- records only — no real religious quotations.

```powershell
python tools\verify_tool.py `
    --sources examples\demo\sources.csv `
    --draft examples\demo\draft.md `
    --ledger ledger\verification-ledger.csv `
    --draft-id TEST-DRAFT-001
```

### Blocked variant — expects DO NOT PUBLISH (exit 1)

The blocked ledger is header-only: it has no human-approval row, so the draft
stays in DO NOT PUBLISH state by default.

```powershell
python tools\verify_tool.py `
    --sources examples\demo\sources.csv `
    --draft examples\demo\draft.md `
    --ledger examples\demo\blocked\ledger.csv `
    --draft-id TEST-DRAFT-001
```

### Against the real (empty) ledger — DO NOT PUBLISH (exit 1)

With the current header-only `ledger/verification-ledger.csv` and no source
records, every run returns DO NOT PUBLISH. That is the intended default.

```powershell
python tools\verify_tool.py `
    --sources examples\demo\sources.csv `
    --draft examples\demo\draft.md `
    --ledger ledger\verification-ledger.csv `
    --draft-id TEST-DRAFT-001
```

## Running the tests

```powershell
python -m unittest discover -s tests -v
```

## Limitations

- The engine checks record presence and human approval only; it does not
  compare quoted text against source text.
- Source records are expected as CSV; no other formats are supported.
- All dates use ISO format YYYY-MM-DD.
- The engine is single-user and local-first; there is no cloud component.

## Safety rules

- Python standard library only. No packages are installed.
- No network imports (socket, urllib, requests, http.client).
- Inputs are never written.
- No LICENSE file is created.
- Nothing is committed or pushed without explicit approval.
