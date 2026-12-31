# Source policy

## Purpose

This policy governs how source material for Quranic verses, translations, Hadith reports,
and scholarly statements is selected, recorded, and used within this toolkit. It exists to
ensure every reference in a draft is traceable to a reliable source and never fabricated.

## Scope

Applies to:

- Quran text and translations used in drafts or teaching material.
- Hadith references (collection, book/chapter, number, text).
- Scholarly statements, opinions, or attributions.
- Any source cited in the verification ledger or exported packages.

## Allowed source types

Use established sources that provide clear bibliographic metadata:

- Quran editions with edition, translator/editor, publisher, and verse-numbering scheme.
- Hadith collections with collection name, book/chapter, hadith number, and where available
  authenticity grading from the cited source.
- Scholarly works with author, title, edition, publisher, and page or section reference.
- Public URLs where content is hosted by the rights holder or an established archive,
  retrieved on a recorded date.

Do not use:

- Unattributed or anonymized web text.
- AI-generated translations or quotations as sources.
- Machine translations of scripture presented as authoritative.
- Fabricated or reconstructed references.
- Sources whose terms of use prohibit reuse for your intended purpose (check and record the
  license).

## Source record fields

Every source must record, at minimum:

| Field | Meaning |
|---|---|
| source_id | Stable identifier used in drafts |
| source_type | quran | hadith | scholarly | translation |
| collection | book or collection name (e.g., Sahih al-Bukhari) |
| reference | verse or hadith locator (e.g., 2:255) |
| arabic_text_ref | reference to the Arabic text if applicable |
| translation_id | approved translation identifier |
| translator | translator name |
| edition | edition or version |
| publisher | publisher |
| url | stable source URL |
| retrieved_at | date retrieved |
| content_hash | checksum of retrieved text |
| verification_status | unverified | verified | disputed | removed |
| reviewer | reviewer name |
| reviewed_at | date reviewed |
| evidence | link to verification evidence |

## Required practices

- Record provenance at retrieval time; do not reconstruct it later.
- State the verse-numbering scheme used (Quran) and where numbering conventions differ.
- Use approved translations only; record translator, edition, and publisher.
- Never paraphrase a translation and present it as the verse text.
- Never alter Arabic text, diacritics, verse boundaries, or add/remove words.
- Verify Hadith collection, book/chapter, number, text, and grading against the cited source.
- Record grading with its source and context; do not present weak reports as established.
- Do not invent or complete a Hadith.
- Do not infer rulings from a report; escalate legal/ritual matters to qualified review.
- Present contested scholarly views as views, with attribution and context.

## Maintenance

- Review sources periodically; translations and scholarly positions change.
- Record corrections and retractions in the ledger, not by overwriting history.
- Keep a changelog note when a source is added, deprecated, or replaced.
- Do not delete source records silently; mark them removed with a date and reason.

## Limitations

This toolkit does not certify authenticity. Source recording is a traceability aid; final
religious judgment rests with qualified human reviewers.