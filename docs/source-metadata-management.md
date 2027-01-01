# Source Metadata Management (Phase 3A)

## Purpose

`tools/source_metadata.py` manages the **source-metadata CSV** files that
describe and track the lifecycle of source records used by the Islamic
Content Creator Toolkit. It validates, lists, and detects duplicates in
metadata files. It never writes to any input file, never connects to the
network, and never decides whether a religious claim is true or authentic.

A source-metadata CSV has 18 columns: the 16 source columns from
`tools/verify_tool.py` (`SOURCE_COLUMNS`, columns 1-16) plus
`metadata_status` and `metadata_last_updated` (columns 17-18). A file that
passes validation can be consumed directly by `verify_tool.py --sources`;
the two extra columns are ignored by the verification engine via DictReader.

## Columns (18)

Columns 1-16 are identical to `SOURCE_COLUMNS` in `tools/verify_tool.py`:
`source_id, source_type, collection, reference, arabic_text_ref,
translation_id, translator, edition, publisher, url, retrieved_at,
content_hash, verification_status, reviewer, reviewed_at, evidence`.

Columns 17-18 (metadata lifecycle):
- `metadata_status`: one of `draft`, `submitted`, `reviewed`, `superseded`.
- `metadata_last_updated`: ISO date `YYYY-MM-DD`.

## Metadata lifecycle

- `draft` — record created but not yet submitted for review.
- `submitted` — record submitted for reviewer attention.
- `reviewed` — reviewer has examined the record.
- `superseded` — record replaced by a newer one; kept for history.

Lifecycle state never overrides `verification_status`. A `reviewed`
metadata row does not make a source `verified`; verification remains a
human decision recorded separately.

## Validation rules V-01 through V-13

- V-01 (reported by `read_metadata`): file must exist and be readable.
- V-02 (reported by `read_metadata`): header must contain all 16
  `SOURCE_COLUMNS` (the metadata columns are required too but checked as
  part of V-04/V-07/V-09).
- V-03: `source_id` non-empty and unique.
- V-04: required fields non-empty (`arabic_text_ref` required for quran).
- V-05: `source_type` in {quran, hadith, scholarly, translation}.
- V-06: `verification_status` in {unverified, verified,
  needs_scholar_review, disputed, removed}.
- V-07: `metadata_status` in {draft, submitted, reviewed, superseded}.
- V-08: `retrieved_at` valid ISO date.
- V-09: `metadata_last_updated` valid ISO date.
- V-10: `reviewed_at` valid ISO date when present.
- V-11: `url` acceptable (http/https with host containing ".", or
  `file://`, `offline:`, `local:` prefixes).
- V-12: `content_hash` non-empty.
- V-13: near-duplicate warning only (same `source_type` + `reference`,
  different `source_id`). Never blocks validation.

V-03 through V-12 produce errors (exit 1). V-13 produces warnings only.

## Duplicate handling

- Exact duplicate `source_id`: blocking error (exit 1).
- Near-duplicate (same `source_type` + `reference`, different
  `source_id`): warning only, never blocking. Reported by `validate`
  (default) and by `dedupe --warn`.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | All checks passed (warnings may still be printed) |
| 1 | Blocking validation failure (DO NOT PUBLISH) |
| 2 | Command-line usage error |

## Commands

### validate

```powershell
python tools\source_metadata.py validate examples\demo\metadata\sources_meta.csv
```

### list

```powershell
python tools\source_metadata.py list examples\demo\metadata\sources_meta.csv
```

### dedupe

```powershell
python tools\source_metadata.py dedupe examples\demo\metadata\sources_meta.csv --warn
```

## Demo files

- `examples/demo/metadata/sources_meta.csv` — valid synthetic TEST- records
  (exit 0, ALL CHECKS PASSED).
- `examples/demo/metadata/blocked/blocked_meta.csv` — invalid records
  (bad date, empty source_id, invalid metadata_status "pending") (exit 1).
- `examples/demo/metadata/blocked/near_duplicate_meta.csv` — near-duplicate
  pair (same source_type + reference, different source_ids) (exit 0 with
  warning).

## Running the tests

```powershell
python -m unittest tests.test_source_metadata -v
python -m unittest tests.test_verify_tool -v
```

## Safety rules

- Python standard library only. No packages are installed.
- No network imports.
- Inputs are never written.
- No LICENSE file is created.
- Nothing is committed or pushed without explicit approval.
- Synthetic TEST- records only in demos; no real religious quotations.
- Final religious judgment rests with qualified human reviewers.
