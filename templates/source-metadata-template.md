# Source Metadata Template

Phase 3A — Islamic Content Creator Toolkit.

## Instructions

1. Copy this file into your working directory (for example
   `metadata\my-sources.md` or `metadata\my-sources.csv`).
2. Fill in one row per source. All examples in this toolkit use synthetic
   `TEST-` identifiers only — never record real Quran verses, Hadith
   narrations, scholarly names, translator names, or reviewer names here.
3. Run validation:

       python tools\source_metadata.py validate metadata\my-sources.csv

4. Fix any fatal errors (exit 1). Near-duplicate warnings (exit 0) must be
   reviewed by a human before records are merged.

## Column reference

See policies/source-metadata-policy.md for the 18-column format and the
validation rules V-01 through V-13. Columns 1-16 match
`tools/verify_tool.py` exactly; columns 17-18 track metadata lifecycle
(`metadata_status`, `metadata_last_updated`).

## Example row (synthetic — do not treat as a real source)

source_id,source_type,collection,reference,arabic_text_ref,translation_id,translator,edition,publisher,url,retrieved_at,content_hash,verification_status,reviewer,reviewed_at,evidence,metadata_status,metadata_last_updated
TEST-EXAMPLE-001,quran,TEST-COLLECTION,2:255,TEST-ARABIC-001,TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher,https://example.test/quran/2:255,2026-01-01,abc123def456,unverified,,,TEST-EVIDENCE-001,draft,2026-01-03

## Rules

- Exact `source_id` duplicates are fatal; near-duplicates are warnings only.
- This template tracks metadata only. It does not verify religious truth or
  authenticity, and it never issues fatwas or rulings.