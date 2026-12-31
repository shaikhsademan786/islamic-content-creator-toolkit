# Publication policy

## Purpose

This policy defines the gate before any religious content produced with this toolkit is
published or shared publicly. The default state is **DO NOT PUBLISH**; publication requires
explicit human review and complete source provenance.

## Default state

No content drafted in this toolkit is approved for publication by default. Unverified,
incomplete, AI-drafted, needs-scholar-review, disputed, or removed material must not be
exported for publication. Only `verified` content that has passed human review may proceed.

## Publication gate

All of the following must be true before publication:

- Every Quran quotation matches the cited edition, translation, and verse numbering exactly.
- Every Hadith reference cites a real collection, book/chapter, number, text, and grading
  with its source context.
- Every scholarly statement has a citable source and is attributed correctly.
- No AI-generated content is presented as verified, authoritative, or a ruling.
- No fabricated citation, grade, scholar attribution, or claim exists anywhere in the draft.
- Source text, translation, reference, and draft have been reviewed side by side by a human.
- The review outcome, reviewer, review date, and evidence are recorded in the ledger.
- The draft carries an explicit export status of `verified` plus `review_passed`.
- Any interpretation is marked as such, with attribution, and is not presented as binding.

## Responsibilities

- **Creator:** ensures sources are recorded, verifies references, keeps the DO NOT PUBLISH
  state until review passes, and includes source provenance in exported packages.
- **Reviewer:** confirms every reference against the source, sets the verification state,
  and records reviewer name, review date, and evidence. Reviewers need not be scholars, but
  contested or legal/ritual interpretations require qualified human review.
- **Maintainer:** keeps policies and templates current and enforces the gate in tooling.

## What must accompany exported content

When exported for publication, a package must include:

- The draft.
- The complete source list with `source_id`, source type, collection, reference, translation
  ID, translator, edition, URL, and retrieval date.
- Verification status per reference.
- Reviewer name, review date, and review evidence.
- An explicit disclaimer that this is educational planning material and not a fatwa or
  religious ruling.

## Disclaimer

This toolkit does not issue legal, ritual, theological, or financial rulings. Published
educational content must state that it is not an authoritative religious ruling and that
qualified scholars should be consulted for matters of religious practice.

## Export blocking

Tooling must block export when:

- Any reference is `unverified`, `needs_scholar_review`, `disputed`, or `removed`.
- Reviewer name, review date, or evidence is missing.
- Any citation lacks source details.
- The disclaimer or provenance section is incomplete.