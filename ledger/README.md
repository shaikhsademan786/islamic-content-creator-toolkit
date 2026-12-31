# Verification ledger

This directory holds the project's verification ledger.

## Ledger file

`verification-ledger.csv` is an append-only record of every source verification and draft
review. It contains a header row only at this stage; no verified content has been recorded.

Do not delete or overwrite historical rows. To correct a record, append a new row with the
correction and mark the previous row as superseded or removed with a reason and date.

## Columns

| Column | Meaning |
|---|---|
| ledger_id | Stable row identifier |
| entry_type | `source` | `draft_review` | `correction` |
| source_id | Reference to the source record (if applicable) |
| draft_id | Reference to the draft (if applicable) |
| reference | Exact reference checked |
| status | `unverified` \| `verified` \| `needs_scholar_review` \| `disputed` \| `removed` |
| checker | Person who performed the check |
| check_date | Date |
| result | `pass` \| `fail` \| `near_match` \| `flagged` |
| reviewer | Person who approved human review |
| review_date | Date of human review |
| evidence | Link to verification evidence |
| notes | Notes and discrepancies |

## Rules

- Manual verification before AI automation.
- A verification is not real unless it records checker, date, reviewer, review date, and evidence.
- Never claim a verification happened unless evidence exists.
- Unverified material stays in DO NOT PUBLISH state.
- This ledger is local-first. Do not add personal information, credentials, or API keys.
