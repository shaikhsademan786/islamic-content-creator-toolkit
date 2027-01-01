# Video Performance Tracking Ledger

## Purpose
A local-first, single-user ledger that records per-video performance metrics.
You append rows manually after exporting data from YouTube Studio (or reading
the analytics dashboard output). No API calls, no automatic uploads.

## Columns (12)
video_id, title, publish_date, views, watch_time_hours, subscribers_gained,
likes, comments, impressions, ctr_percent, avg_view_duration_sec, is_shorts,
notes

## Rules
- video_id must be non-empty and unique.
- publish_date must be ISO YYYY-MM-DD when present.
- Numeric fields may be blank but must be non-negative integers/decimals when present.
- is_shorts must be one of: true, false, (blank).
- Default state: DO NOT PUBLISH — this ledger never publishes anything.
