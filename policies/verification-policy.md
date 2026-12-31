# Verification policy

## Purpose

This policy defines the verification workflow for religious content in this toolkit. It
exists so that no draft is published unless every Quran quotation, Hadith reference,
translation, and scholarly statement is traceable to a reliable source and reviewed by a
human.

## Manual verification before AI automation

AI assistance, when added, comes after the manual source workflow is proven. AI output is
never a verified source, never a citation authority, and never a reviewer. Deterministic
checks against a curated corpus take priority over model confidence.

## Verification states

Every source record and draft reference carries one of these explicit states:

| State | Meaning | May be published? |
|---|---|---|
| `unverified` | Drafted but not checked | No |
| `verified` | Checked against the source; text, reference, translation, and attribution match | Yes, if review passes |
| `needs_scholar_review` | Verified text but interpretation requires qualified review | No, not until cleared |
| `disputed` | Conflict between sources or contested attribution | No |
| `removed` | Source withdrawn or found unreliable | No |

The toolkit maintains a strict **DO NOT PUBLISH** state: unverified, needs-scholar-review,
disputed, or removed material is blocked from export for publication by default. Only
`verified` material with a passed human review may be exported.

## Verification workflow

1. **Record.** Create a source record for every reference using `templates/source-record-template.md`.
   Include source details, translation/translator/edition, retrieval date, and URL.
2. **Retrieve.** Obtain the text from the cited source, not from memory or AI generation.
3. **Normalize.** Parse and normalize references; reject malformed or out-of-range citations.
4. **Resolve.** Look up every reference in the corpus; require an exact or explicitly allowed match.
5. **Compare.** Check text, translation, verse/Hadith numbering, translator attribution, and
   edition against the source using deterministic checks. Flag near-matches for human review.
6. **Attribute.** Confirm translator, edition, scholar attribution, and grading source where
   applicable.
7. **Claim check.** Flag prohibited claims, fatwa-like language, or unsupported attributions.
8. **Review.** Human reviewer inspects source text, translation, reference, and draft side by
   side.
9. **Decide.** Reviewer sets `verified`, `needs_scholar_review`, `disputed`, or `removed`,
   records reviewer name, review date, and evidence.
10. **Export.** Only verified drafts may be exported, with sources and verification status
    included.

## Verification record fields

| Field | Meaning |
|---|---|
| source_id | Reference to the source record |
| draft_id | Reference to the draft being checked |
| reference | Exact reference checked |
| status | one of the verification states above |
| checker | person who performed the check |
| check_date | date |
| result | pass | fail | near_match | flagged |
| notes | what was checked and any discrepancy |
| reviewer | person who approved review |
| review_date | date of human review |
| evidence | link to verification evidence |

## Prohibited practices

- Fabricating citations, authenticity grades, scholar names, rulings, or claims.
- Presenting a translation as Quranic text.
- Presenting an AI draft as verified content.
- Presenting AI output as a fatwa or religious ruling.
- Removing the DO NOT PUBLISH state without evidence.
- Exporting content with `unverified`, `needs_scholar_review`, `disputed`, or `removed`
  references.
- Altering verified source records without recording the change.

## Evidence requirements

A verification is not real unless it records what was checked, who checked it, when, and
where the evidence is. Never claim a verification happened unless evidence exists.

## Testing

Maintain a golden dataset of known verses and Hadith with expected references and
translations. Run regression tests for missing references, fabricated numbers, out-of-range
values, altered text, wrong translations, duplicate sources, and adversarial prompts whenever
the corpus, translation, or template changes.