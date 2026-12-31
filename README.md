# Islamic Content Creator Toolkit

A free, open-source toolkit to help creators plan educational Islamic videos.

## Project status

This project is in a **manual, documentation-first stage**. It currently contains governance
and policy documentation, templates, and an empty verification ledger. No software, CLI, AI
feature, cloud backend, or user interface has been built yet.

No release has been made, and no public distribution of religious content should occur until
the verification workflow described below is followed.

## What this toolkit is for

Planning and producing educational Islamic video content with human review and verified
source provenance:

- Content briefs and series planning
- Script planning
- Caption and SEO planning (titles, descriptions, hashtags)
- Source and reference recording
- Verification review before publication
- Export for manual publishing

## Core principles

1. **Manual verification before AI automation.** Any AI assistance comes after a manual,
   verifiable source workflow exists, and AI output is never treated as a verified source.
2. **Deterministic checks before model confidence.** Source references are resolved against a
   curated corpus by code or documented manual steps, not by an AI model's memory.
3. **Local-first, CLI-first, single-user.** Data stays on the user's device by default.
   There is no cloud backend, no user accounts, and no automated publishing system.
4. **No public release without human review and provenance.** Religious content is never
   published from this toolkit unless every Quran quotation, Hadith reference, translation,
   and scholarly statement is verified against a reliable source and recorded with evidence.
5. **Strict DO NOT PUBLISH state.** Unverified, AI-drafted, or incomplete content carries an
   explicit status that prevents export for publication until human review passes.
6. **No fatwas or religious rulings.** This toolkit plans and drafts educational content. It
   does not issue legal, ritual, theological, or financial rulings, and it must not present
   AI-generated material as an authoritative ruling.
7. **Never fabricate citations, grades, or claims.** Quotations, translations, Hadith
   authenticity grades, and scholarly attributions require reliable references.

## Current contents

- `README.md` — project overview, principles, status, and roadmap
- `CONTRIBUTING.md` — contribution workflow and standards
- `SECURITY.md` — security expectations, reporting, secrets, and data protection
- `.gitignore` — local runtime data, secrets, caches, and build outputs
- `policies/source-policy.md` — sourcing rules for Quran, Hadith, and translations
- `policies/verification-policy.md` — verification workflow, states, and records
- `policies/publication-policy.md` — publication gate and responsibilities
- `templates/content-draft-template.md` — draft planning template
- `templates/source-record-template.md` — source record template
- `templates/verification-checklist.md` — pre-publication checklist
- `ledger/README.md` — how to use the verification ledger
- `ledger/verification-ledger.csv` — empty ledger header only (no verified content yet)

## What is intentionally absent

- No `LICENSE` file yet. A license will be added only with your explicit approval.
- No AI chat interface.
- No cloud backend or multi-user service.
- No automated publishing system.
- No verified sample religious content.
- No dependency manifest, build system, tests, or CI yet.

## Phase 2 — Verification engine

`tools/verify_tool.py` is a minimal, local-first CLI that checks source records,
draft references, and the human-approval ledger before any content can leave
DO NOT PUBLISH state. It uses the Python standard library only and never writes
to its inputs, connects to the network, or publishes anything.

Run it from Windows PowerShell:

    python tools\verify_tool.py ^
        --sources examples\demo\sources.csv ^
        --draft examples\demo\draft.md ^
        --ledger ledger\verification-ledger.csv ^
        --draft-id TEST-DRAFT-001

Exit code 0 means all checks passed; exit code 1 means DO NOT PUBLISH. The
engine does not verify religious truth or authenticity — that remains with
qualified human reviewers. Full details: docs/verification-engine.md.

## Roadmap summary

1. Phase 0 — Governance and documentation (this stage).
2. Phase 1 — Manual verification workflow using templates and the ledger.
3. Phase 2 — Local CLI core with deterministic citation checks.
4. Phase 3 — Optional AI drafting behind an abstraction (never replacing verification).
5. Phase 4 — Local user interface for browsing, review, and export.

## Maintainer

GitHub: https://github.com/shaikhsademan786

This is an independent community project. AI-generated content must not be presented as an
authoritative religious ruling or fatwa.