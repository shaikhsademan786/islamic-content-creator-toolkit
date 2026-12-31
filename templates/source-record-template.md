# Source record template

Complete one record per source. Do not record a source you have not retrieved from the
cited publication or website.

| Field | Value |
|---|---|
| source_id | |
| source_type | `quran` \| `hadith` \| `translation` \| `scholarly` |
| collection | |
| reference | |
| arabic_text_ref | |
| translation_id | |
| translator | |
| edition | |
| publisher | |
| url | |
| retrieved_at | |
| content_hash | |
| verification_status | `unverified` |
| reviewer | |
| reviewed_at | |
| evidence | |

## Notes

- `source_id`: a stable short identifier referenced in drafts (e.g., `Q2:255-SAHIH`).
- `reference`: verse locator for Quran (e.g., `2:255`) or Hadith locator
  (e.g., `Sahih al-Bukhari, Book X, Hadith N`).
- `content_hash`: checksum of the retrieved text so changes are detectable.
- `verification_status`: starts as `unverified`; set by the reviewer after checking.
- `evidence`: link to or description of the verification evidence.

Never fabricate citations, authenticity grades, scholar names, rulings, or claims.