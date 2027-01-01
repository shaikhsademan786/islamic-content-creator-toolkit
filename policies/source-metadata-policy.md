# Source Metadata Management Policy

Part of Phase 3A of the Islamic Content Creator Toolkit.

## Purpose

This policy governs source metadata records: the descriptive metadata that
accompanies every source record used in content planning (Quran verses,
Hadith references, scholarly works, translations). Source metadata records
what a source is, where it was retrieved from, and its current review state.
It does not establish the religious truth or authenticity of anything the
source contains.

## Scope

Applies to all source-metadata CSV files maintained in this toolkit, starting
with `examples/demo/metadata/sources_meta.csv`. All records in examples use
synthetic `TEST-` identifiers only. No real Quran verses, Hadith narrations,
scholarly attributions, translator names, or reviewer names may be recorded
here.

## Record format

A source-metadata CSV has 18 columns:

| # | Column | Required | Notes |
|---|--------|----------|-------|
| 1 | source_id | Yes | Unique; non-empty |
| 2 | source_type | Yes | quran, hadith, scholarly, or translation |
| 3 | collection | No | Collection or surah/book name |
| 4 | reference | Yes | Verse, Hadith, or work reference |
| 5 | arabic_text_ref | Yes for quran | Reference to the Arabic text |
| 6 | translation_id | Yes | Translation identifier |
| 7 | translator | Yes | Translator name |
| 8 | edition | Yes | Edition |
| 9 | publisher | Yes | Publisher |
| 10 | url | Yes | http/https URL with host, or offline:// local:// file:// |
| 11 | retrieved_at | Yes | ISO date YYYY-MM-DD |
| 12 | content_hash | Yes | Non-empty content digest |
| 13 | verification_status | Yes | unverified, verified, needs_scholar_review, disputed, removed |
| 14 | reviewer | Yes | Reviewer name |
| 15 | reviewed_at | Yes when present | ISO date YYYY-MM-DD |
| 16 | evidence | Yes | Evidence reference |
| 17 | metadata_status | Yes | draft, submitted, reviewed, superseded |
| 18 | metadata_last_updated | Yes | ISO date YYYY-MM-DD of the last manual change |

Columns 1-16 match `tools/verify_tool.py` SOURCE_COLUMNS exactly, so a
metadata file that passes this policy can be consumed directly by the
verification engine with `--sources`. Columns 17-18 are tracked by this tool
only and are ignored by the verification engine.

## Metadata lifecycle

| Status | Meaning |
|--------|---------|
| draft | Metadata is being authored; not yet reviewed |
| submitted | Metadata submitted for review |
| reviewed | Metadata reviewed and current |
| superseded | Metadata replaced by a newer row |

A row moves through the lifecycle only by human action. This tool never
changes `metadata_status` or `metadata_last_updated` automatically;
`metadata_last_updated` must be set to the date of any manual change.

## Validation rules (V-01 to V-13)

V-01  File present and readable; header row exists
V-02  All 16 source columns present in the header
V-03  `source_id` non-empty and unique (exact duplicate = fatal)
V-04  Required fields non-empty; `arabic_text_ref` required for quran
V-05  `source_type` uses an allowed value
V-06  `verification_status` uses an allowed value
V-07  `metadata_status` uses an allowed value
V-08  `retrieved_at` valid ISO date
V-09  `metadata_last_updated` valid ISO date
V-10  `reviewed_at` valid ISO date when present
V-11  `url` acceptable (http/https with host, or offline:// local:// file://)
V-12  `content_hash` non-empty
V-13  Near-duplicate (same `source_type` + `reference`, different `source_id`)
      = warning only, never fatal

## Duplicate handling

- Exact `source_id` duplicate: fatal error (exit 1).
- Near-duplicate (same `source_type` and `reference`, different `source_id`):
  warning only (exit 0); reviewed by a human before any merge.

## Immutability and safety

- This tool never writes to its input CSV files.
- It never connects to the network.
- It never decides whether a religious claim is true or authentic.
- Default outcome for any failure: DO NOT PUBLISH.
- No real religious quotations, citations, grades, or scholar names in
  examples.