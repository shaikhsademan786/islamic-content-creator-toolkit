#!/usr/bin/env python3
"""
youtube_workflow.py — YouTube Channel Growth & Video Creation Workflow (Phase 4).

Local-first, CLI-first, single-user workflow for the Islamic Content Creator
Toolkit. Every module reads local files that the user exports or writes
manually. There are no network calls, no API credentials, no automatic
uploads, and no publishing.

Modules (implemented incrementally):
  1. analytics-dashboard  — summarize a YouTube Studio CSV export
  2. performance-track    — maintain a local video performance ledger
  3. shorts-script        — Hindi Islamic Shorts script generator
  4. scene-prompts        — scene-by-scene AI video prompts
  5. vo-subtitles         — Hindi VO reading list + SRT/VTT subtitles
  6. seo-metadata         — SEO titles, descriptions, hashtags, tags
  7. export-checklist     — 9:16, 1080x1920 export checklist

Safety rules:
  - Python standard library only. No packages installed.
  - No network imports.
  - Inputs are read only; nothing is uploaded or auto-published.
  - Never invents analytics or religious references.
  - Synthetic TEST- examples only.
"""

import argparse
import csv
import html
import json
import os
import sys
from datetime import date

# ---------------------------------------------------------------------------
# Module 1: analytics-dashboard — YouTube Studio CSV export column aliases
# ---------------------------------------------------------------------------

TITLE_ALIASES = {"video title", "title", "video_title"}
PUBLISH_ALIASES = {"video publish time", "publish date", "published at", "publish time"}
VIEWS_ALIASES = {"views", "view count"}
WATCHTIME_ALIASES = {"watch time (hours)", "watch time hours", "watch time", "watch_time_hours"}
SUBSCRIBERS_ALIASES = {"subscribers", "subscribers gained", "net subscribers"}
IMPRESSIONS_ALIASES = {"impressions"}
CTR_ALIASES = {"impressions click-through rate (%)", "ctr", "click-through rate", "impressions click through rate"}
AVD_ALIASES = {"average view duration", "avd", "avg view duration"}
AVGPCT_ALIASES = {"average view percentage", "avp", "avg view percentage"}
LIKES_ALIASES = {"likes"}
COMMENTS_ALIASES = {"comments"}


def _normalize(value):
    return " ".join(str(value).strip().lower().split())


def _find_col(fieldnames, aliases):
    """Return the actual header name matching any alias, case-insensitively."""
    norm_map = {_normalize(fn): fn for fn in fieldnames}
    for alias in aliases:
        key = _normalize(alias)
        if key in norm_map:
            return norm_map[key]
    return None


def _parse_number(raw):
    """Parse a possibly-formatted number (commas, optional trailing %)."""
    if raw is None:
        return None
    s = str(raw).strip()
    if s == "" or s.lower() in {"-", "n/a", "na", "—", "–"}:
        return None
    is_pct = s.endswith("%")
    s = s.replace("%", "").replace(",", "").strip()
    try:
        val = float(s)
    except ValueError:
        return None
    return val / 100.0 if is_pct else val


def _parse_int(raw):
    val = _parse_number(raw)
    if val is None:
        return None
    return int(round(val))


def _parse_avd(raw):
    """Parse average view duration: '2:30' (MM:SS) or seconds as a number."""
    if raw is None:
        return None
    s = str(raw).strip()
    if s == "" or s.lower() in {"-", "n/a", "na", "—", "–"}:
        return None
    if ":" in s:
        parts = s.split(":")
        try:
            if len(parts) == 2:
                return int(parts[0]) * 60 + int(parts[1])
            if len(parts) == 3:
                return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        except ValueError:
            return None
    try:
        return float(s)
    except ValueError:
        return None


def _fmt_seconds(seconds):
    if seconds is None:
        return "n/a"
    total = int(round(seconds))
    minutes, secs = divmod(total, 60)
    return "%d:%02d" % (minutes, secs)


def _fmt_pct(value):
    """value is already a percentage number as shown in Studio exports (e.g. 4.20 = 4.20%)."""
    if value is None:
        return "n/a"
    return "%.2f" % value


def _fmt_int(value):
    if value is None:
        return "n/a"
    return "%d" % value


# ---------------------------------------------------------------------------
# Module 1 handler
# ---------------------------------------------------------------------------

def cmd_analytics_dashboard(args):
    path = args.csv
    if not os.path.isfile(path):
        print("ERROR: YouTube Studio CSV not found: %s" % path)
        return 1
    try:
        with open(path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            fieldnames = reader.fieldnames or []
            rows = list(reader)
    except OSError as exc:
        print("ERROR: could not read CSV: %s" % exc)
        return 1

    if not fieldnames:
        print("ERROR: CSV has no header row")
        return 1

    col_title = _find_col(fieldnames, TITLE_ALIASES)
    col_publish = _find_col(fieldnames, PUBLISH_ALIASES)
    col_views = _find_col(fieldnames, VIEWS_ALIASES)
    col_watch = _find_col(fieldnames, WATCHTIME_ALIASES)
    col_subs = _find_col(fieldnames, SUBSCRIBERS_ALIASES)
    col_impr = _find_col(fieldnames, IMPRESSIONS_ALIASES)
    col_ctr = _find_col(fieldnames, CTR_ALIASES)
    col_avd = _find_col(fieldnames, AVD_ALIASES)
    col_avgpct = _find_col(fieldnames, AVGPCT_ALIASES)
    col_likes = _find_col(fieldnames, LIKES_ALIASES)
    col_comments = _find_col(fieldnames, COMMENTS_ALIASES)

    records = []
    for row in rows:
        title = (row.get(col_title) or "").strip() if col_title else "(untitled)"
        publish = (row.get(col_publish) or "").strip() if col_publish else ""
        views = _parse_int(row.get(col_views)) if col_views else None
        watch = _parse_number(row.get(col_watch)) if col_watch else None
        subs = _parse_int(row.get(col_subs)) if col_subs else None
        impr = _parse_int(row.get(col_impr)) if col_impr else None
        ctr = _parse_number(row.get(col_ctr)) if col_ctr else None
        avd = _parse_avd(row.get(col_avd)) if col_avd else None
        avgpct = _parse_number(row.get(col_avgpct)) if col_avgpct else None
        likes = _parse_int(row.get(col_likes)) if col_likes else None
        comments = _parse_int(row.get(col_comments)) if col_comments else None
        records.append({
            "title": title,
            "publish": publish,
            "views": views,
            "watch": watch,
            "subs": subs,
            "impr": impr,
            "ctr": ctr,
            "avd": avd,
            "avgpct": avgpct,
            "likes": likes,
            "comments": comments,
        })

    if args.format == "html" or args.out:
        return _write_html_dashboard(records, args.out)

    _print_dashboard_table(records)
    return 0


def _totals(records):
    def safe_sum(key, func):
        vals = [r[key] for r in records if r.get(key) is not None]
        if not vals:
            return None
        return func(vals)

    total_views = safe_sum("views", sum)
    total_watch = safe_sum("watch", sum)
    total_subs = safe_sum("subs", sum)
    total_impr = safe_sum("impr", sum)
    total_likes = safe_sum("likes", sum)
    total_comments = safe_sum("comments", sum)

    ctr_vals = [r["ctr"] for r in records if r.get("ctr") is not None]
    avg_ctr = (sum(ctr_vals) / len(ctr_vals)) if ctr_vals else None

    avd_vals = [r["avd"] for r in records if r.get("avd") is not None]
    avg_avd = (sum(avd_vals) / len(avd_vals)) if avd_vals else None

    avgpct_vals = [r["avgpct"] for r in records if r.get("avgpct") is not None]
    avg_avgpct = (sum(avgpct_vals) / len(avgpct_vals)) if avgpct_vals else None

    return {
        "count": len(records),
        "views": total_views,
        "watch": total_watch,
        "subs": total_subs,
        "impr": total_impr,
        "ctr": avg_ctr,
        "avd": avg_avd,
        "avgpct": avg_avgpct,
        "likes": total_likes,
        "comments": total_comments,
    }


def _print_dashboard_table(records):
    cols = [
        ("Video", "title", 32, lambda r: r["title"]),
        ("Publish", "publish", 12, lambda r: r["publish"]),
        ("Views", "views", 9, lambda r: _fmt_int(r["views"])),
        ("Watch h", "watch", 9, lambda r: _fmt_int(r["watch"]) if r["watch"] is None else "%.2f" % r["watch"]),
        ("Subs", "subs", 8, lambda r: _fmt_int(r["subs"])),
        ("CTR %", "ctr", 8, lambda r: _fmt_pct(r["ctr"])),
        ("AVD", "avd", 7, lambda r: _fmt_seconds(r["avd"])),
        ("Impr.", "impr", 10, lambda r: _fmt_int(r["impr"])),
    ]

    def trunc(text, width):
        text = str(text)
        return (text[: width - 1] + "…") if len(text) > width else text

    header = " | ".join(trunc(name, width).ljust(width) for name, _, width, _ in cols)
    sep = "-+-".join("-" * width for _, _, width, _ in cols)
    print(header)
    print(sep)
    for r in records:
        line = " | ".join(trunc(fn(r), width).ljust(width) for _, _, width, fn in cols)
        print(line)
    print(sep)

    t = _totals(records)
    print("TOTALS: videos=%d views=%s watch(h)=%s subscribers=%s avgCTR=%s avgAVD=%s impressions=%s likes=%s comments=%s"
          % (t["count"], _fmt_int(t["views"]),
             "n/a" if t["watch"] is None else "%.2f" % t["watch"],
             _fmt_int(t["subs"]), _fmt_pct(t["ctr"]), _fmt_seconds(t["avd"]),
             _fmt_int(t["impr"]), _fmt_int(t["likes"]), _fmt_int(t["comments"])))


def _write_html_dashboard(records, out_path):
    t = _totals(records)
    rows_html = ""
    for r in records:
        rows_html += (
            "<tr>"
            + "<td>%s</td>" % html.escape(r["title"])
            + "<td>%s</td>" % html.escape(r["publish"])
            + "<td class='num'>%s</td>" % _fmt_int(r["views"])
            + "<td class='num'>%s</td>" % ("n/a" if r["watch"] is None else "%.2f" % r["watch"])
            + "<td class='num'>%s</td>" % _fmt_int(r["subs"])
            + "<td class='num'>%s</td>" % _fmt_pct(r["ctr"])
            + "<td class='num'>%s</td>" % _fmt_seconds(r["avd"])
            + "<td class='num'>%s</td>" % _fmt_int(r["impr"])
            + "</tr>\n"
        )

    html_doc = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>YouTube Analytics Dashboard (TEST data)</title>
<style>
  body { font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 24px; background: #f7f7f9; color: #1a1a1a; }
  h1 { font-size: 1.5rem; margin-bottom: 8px; }
  .muted { color: #666; font-size: 0.9rem; }
  table { border-collapse: collapse; width: 100%%; margin-top: 16px; background: #fff; }
  th, td { border: 1px solid #ddd; padding: 8px 10px; text-align: left; font-size: 0.9rem; }
  th { background: #eee; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }
  td.num { text-align: right; }
  tr:nth-child(even) td { background: #fafafa; }
  .totals { font-weight: 700; background: #f0f0f0; }
  .note { margin-top: 16px; font-size: 0.85rem; color: #666; }
  .warn { color: #b00020; }
</style>
</head>
<body>
<h1>YouTube Analytics Dashboard</h1>
<p class="muted">Local summary of a manually exported YouTube Studio CSV. TEST data only — no real analytics, no API calls.</p>
<table>
<thead>
<tr>
<th>Video</th><th>Publish</th><th class="num">Views</th><th class="num">Watch (h)</th><th class="num">Subscribers</th><th class="num">CTR %%</th><th class="num">AVD</th><th class="num">Impr.</th>
</tr>
</thead>
<tbody>
%s
</tbody>
<tfoot>
<tr class="totals">
<td>TOTALS (%d videos)</td><td></td>
<td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td>
</tr>
</tfoot>
</table>
<p class="note">Avg CTR = %s | Avg AVD = %s | Total likes = %s | Total comments = %s</p>
<p class="note warn">Default state: DO NOT PUBLISH. This dashboard never contacts YouTube and never invents numbers.</p>
</body>
</html>
""" % (
        rows_html,
        t["count"],
        _fmt_int(t["views"]),
        "n/a" if t["watch"] is None else "%.2f" % t["watch"],
        _fmt_int(t["subs"]),
        _fmt_pct(t["ctr"]),
        _fmt_seconds(t["avd"]),
        _fmt_int(t["impr"]),
        _fmt_pct(t["ctr"]),
        _fmt_seconds(t["avd"]),
        _fmt_int(t["likes"]),
        _fmt_int(t["comments"]),
    )

    target = out_path
    if not target:
        print(html_doc)
        return 0
    try:
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(html_doc)
    except OSError as exc:
        print("ERROR: could not write HTML report: %s" % exc)
        return 1
    print("WROTE HTML dashboard: %s (%d videos)" % (target, t["count"]))
    return 0


# ---------------------------------------------------------------------------
# Module 2: performance-track — local video performance ledger
# ---------------------------------------------------------------------------

LEDGER_COLUMNS = [
    "video_id", "title", "publish_date", "views", "watch_time_hours",
    "subscribers_gained", "likes", "comments", "impressions", "ctr_percent",
    "avg_view_duration_sec", "is_shorts", "notes",
]

_NUMERIC_FIELDS = {"views", "watch_time_hours", "subscribers_gained", "likes",
                   "comments", "impressions", "ctr_percent", "avg_view_duration_sec"}


def _is_iso_date(value):
    v = (value or "").strip()
    if v == "":
        return True  # optional
    try:
        date.fromisoformat(v)
        return True
    except ValueError:
        return False


def _validate_ledger_row(row):
    errors = []
    vid = (row.get("video_id") or "").strip()
    if vid == "":
        errors.append("video_id must be non-empty")
    pd = (row.get("publish_date") or "").strip()
    if pd != "" and not _is_iso_date(pd):
        errors.append("publish_date must be ISO YYYY-MM-DD")
    for f in _NUMERIC_FIELDS:
        raw = (row.get(f) or "").strip()
        if raw == "":
            continue
        try:
            val = float(raw)
        except ValueError:
            errors.append("%s must be a number" % f)
            continue
        if val < 0:
            errors.append("%s must be non-negative" % f)
    ish = (row.get("is_shorts") or "").strip().lower()
    if ish not in {"", "true", "false"}:
        errors.append("is_shorts must be true, false, or blank")
    return errors


def read_ledger(path):
    errors = []
    records = []
    if not os.path.isfile(path):
        errors.append("ledger CSV not found: %s" % path)
        return records, errors
    try:
        with open(path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                errors.append("ledger CSV is empty or has no header row")
                return records, errors
            missing = [c for c in LEDGER_COLUMNS if c not in reader.fieldnames]
            if missing:
                errors.append("ledger CSV missing columns: %s" % ", ".join(missing))
            for row_num, row in enumerate(reader, start=2):
                records.append((row_num, row))
    except OSError as exc:
        errors.append("could not read ledger CSV: %s" % exc)
    return records, errors


def _print_ledger(records):
    if not records:
        print("No ledger entries.")
        return
    print(" | ".join(LEDGER_COLUMNS))
    print("-" * 80)
    for _rn, row in records:
        print(" | ".join((row.get(c) or "").strip() for c in LEDGER_COLUMNS))
    print("%d entry/entries." % len(records))


def cmd_performance_list(args):
    records, errors = read_ledger(args.csv)
    for e in errors:
        print("ERROR: %s" % e)
    if errors:
        return 1
    _print_ledger(records)
    return 0


def cmd_performance_add(args):
    path = args.csv
    row = {c: "" for c in LEDGER_COLUMNS}
    row["video_id"] = args.video_id
    row["title"] = args.title or ""
    row["publish_date"] = args.publish_date or ""
    row["views"] = "" if args.views is None else str(args.views)
    row["watch_time_hours"] = "" if args.watch_time_hours is None else str(args.watch_time_hours)
    row["subscribers_gained"] = "" if args.subscribers_gained is None else str(args.subscribers_gained)
    row["likes"] = "" if args.likes is None else str(args.likes)
    row["comments"] = "" if args.comments is None else str(args.comments)
    row["impressions"] = "" if args.impressions is None else str(args.impressions)
    row["ctr_percent"] = "" if args.ctr_percent is None else str(args.ctr_percent)
    row["avg_view_duration_sec"] = "" if args.avg_view_duration_sec is None else str(args.avg_view_duration_sec)
    row["is_shorts"] = args.is_shorts or ""
    row["notes"] = args.notes or ""

    errs = _validate_ledger_row(row)
    if errs:
        for e in errs:
            print("ERROR: %s" % e)
        print("RESULT: DO NOT PUBLISH — validation failed.")
        return 1

    if os.path.isfile(path):
        existing, read_errs = read_ledger(path)
        if read_errs:
            for e in read_errs:
                print("ERROR: %s" % e)
            return 1
        existing_ids = {(r.get("video_id") or "").strip() for _, r in existing}
        if row["video_id"].strip() in existing_ids:
            print("ERROR: duplicate video_id %r" % row["video_id"])
            return 1

    write_header = not os.path.isfile(path)
    try:
        with open(path, "a", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=LEDGER_COLUMNS)
            if write_header:
                writer.writeheader()
            writer.writerow(row)
    except OSError as exc:
        print("ERROR: could not write ledger: %s" % exc)
        return 1
    print("ADDED: %s" % row["video_id"])
    return 0


def cmd_performance_validate(args):
    records, errors = read_ledger(args.csv)
    for e in errors:
        print("ERROR: %s" % e)
    if errors:
        return 1
    any_err = False
    seen = set()
    for row_num, row in records:
        vid = (row.get("video_id") or "").strip()
        if vid in seen:
            print("ERROR: row %d: duplicate video_id %r" % (row_num, vid))
            any_err = True
        seen.add(vid)
        errs = _validate_ledger_row(row)
        for e in errs:
            print("ERROR: row %d: %s" % (row_num, e))
            any_err = True
    if any_err:
        print("RESULT: DO NOT PUBLISH — validation failed.")
        return 1
    print("RESULT: ALL CHECKS PASSED (%d entries)." % len(records))
    return 0


# ---------------------------------------------------------------------------
# Module 3: shorts-script — Hindi Islamic Shorts script generator
# ---------------------------------------------------------------------------

SHORTS_THEMES = {
    "gratitude": "शुक्रगुज़ारी (gratitude)",
    "patience": "सब्र (patience)",
    "kindness": "मेहब्बत और दया (kindness)",
    "honesty": "सच्चाई (honesty)",
}


def _shorts_script(topic, duration_seconds=60):
    """Generate a synthetic TEST-only Hindi/Hinglish Shorts script.

    Never invents Quran or Hadith references. Uses generic Islamic themes only.
    Human verification is mandatory for any religious content.
    """
    theme_key = (topic or "gratitude").strip().lower()
    theme = SHORTS_THEMES.get(theme_key, theme_key)
    hook = "अस्सलामु अलैकुम! क्या आप जानते हैं कि %s आपकी ज़िंदगी बदल सकता है?" % theme
    body = "इस छोटे से वीडियो में हम %s के बारे में बात करेंगे. यह एक TEST उदाहरण है." % theme
    cta = "वीडियो पसंद आया तो लाइक करें और शेयर करें. सदस्यता लें."
    disclaimer = ("[DISCLAIMER] यह एक सिंथेटिक TEST स्क्रिप्ट है. कोई कुरान या हदीस का हवाला "
                  "नहीं दिया गया है. धार्मिक सामग्री की मानव समीक्षा अनिवार्य है.")
    return {
        "title": "TEST: %s — Islamic Shorts" % theme,
        "duration_seconds": duration_seconds,
        "topic": topic,
        "theme": theme,
        "hook": hook,
        "body": body,
        "cta": cta,
        "disclaimer": disclaimer,
    }


def cmd_shorts_script(args):
    script = _shorts_script(args.topic, args.duration_seconds)
    lines = []
    lines.append("TITLE: %s" % script["title"])
    lines.append("TOPIC: %s" % script["topic"])
    lines.append("THEME: %s" % script["theme"])
    lines.append("DURATION_SECONDS: %d" % script["duration_seconds"])
    lines.append("")
    lines.append("HOOK: %s" % script["hook"])
    lines.append("")
    lines.append("BODY: %s" % script["body"])
    lines.append("")
    lines.append("CTA: %s" % script["cta"])
    lines.append("")
    lines.append(script["disclaimer"])
    output = "\n".join(lines) + "\n"
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(output)
        except OSError as exc:
            print("ERROR: could not write script: %s" % exc)
            return 1
        print("WROTE script: %s" % args.out)
    else:
        print(output, end="")
    return 0


# ---------------------------------------------------------------------------
# Module 4: scene-prompts — scene-by-scene AI video prompt generator
# ---------------------------------------------------------------------------

def _scene_prompts(script, num_scenes=4, duration_seconds=60):
    """Break a script into scenes with AI image/video prompts."""
    scenes = []
    segment = duration_seconds // num_scenes
    for i in range(num_scenes):
        start = i * segment
        end = start + segment if i < num_scenes - 1 else duration_seconds
        scenes.append({
            "scene": i + 1,
            "start": start,
            "end": end,
            "description": "Scene %d illustrating %s" % (i + 1, script.get("theme", "")),
            "visual_prompt": "TEST visual: vertical 9:16 frame illustrating %s" % script.get("theme", ""),
            "audio_prompt": "TEST audio: Hindi VO saying %s" % script.get("hook", "")[:60],
        })
    return scenes


def cmd_scene_prompts(args):
    if args.script:
        try:
            with open(args.script, "r", encoding="utf-8") as fh:
                script = json.load(fh)
        except (OSError, ValueError) as exc:
            print("ERROR: could not read script: %s" % exc)
            return 1
    else:
        script = _shorts_script(args.topic, args.duration_seconds)

    scenes = _scene_prompts(script, args.scenes, script.get("duration_seconds", args.duration_seconds))
    lines = []
    lines.append("SCENE-BY-SCENE AI VIDEO PROMPTS (TEST data)")
    lines.append("Script: %s" % script.get("title", ""))
    lines.append("")
    for sc in scenes:
        lines.append("Scene %d (%d-%d sec):" % (sc["scene"], sc["start"], sc["end"]))
        lines.append("  Description: %s" % sc["description"])
        lines.append("  Visual: %s" % sc["visual_prompt"])
        lines.append("  Audio: %s" % sc["audio_prompt"])
        lines.append("")
    lines.append("[DISCLAIMER] सिंथेटिक TEST डेटा. धार्मिक सामग्री की मानव समीक्षा अनिवार्य है.")
    output = "\n".join(lines) + "\n"
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(output)
        except OSError as exc:
            print("ERROR: could not write prompts: %s" % exc)
            return 1
        print("WROTE scene prompts: %s" % args.out)
    else:
        print(output, end="")
    return 0


# ---------------------------------------------------------------------------
# Module 5: vo-subtitles — Hindi VO reading list + SRT/VTT subtitles
# ---------------------------------------------------------------------------

def _fmt_srt_time(seconds):
    total = int(round(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return "%02d:%02d:%02d,000" % (h, m, s)


def _fmt_vtt_time(seconds):
    total = int(round(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return "%02d:%02d:%02d.000" % (h, m, s)


def _vo_subtitles(script, scenes, fmt="srt"):
    entries = []
    for sc in scenes:
        text = "[TEST VO] %s" % sc["description"]
        entries.append((sc["start"], sc["end"], text))
    if fmt == "vtt":
        lines = ["WEBVTT", ""]
        for start, end, text in entries:
            lines.append("%s --> %s" % (_fmt_vtt_time(start), _fmt_vtt_time(end)))
            lines.append(text)
            lines.append("")
        return "\n".join(lines)
    else:  # srt
        lines = []
        for idx, (start, end, text) in enumerate(entries, start=1):
            lines.append(str(idx))
            lines.append("%s --> %s" % (_fmt_srt_time(start), _fmt_srt_time(end)))
            lines.append(text)
            lines.append("")
        return "\n".join(lines)


def cmd_vo_subtitles(args):
    if args.script:
        try:
            with open(args.script, "r", encoding="utf-8") as fh:
                script = json.load(fh)
        except (OSError, ValueError) as exc:
            print("ERROR: could not read script: %s" % exc)
            return 1
    else:
        script = _shorts_script(args.topic, args.duration_seconds)

    scenes = _scene_prompts(script, args.scenes, script.get("duration_seconds", args.duration_seconds))
    output = _vo_subtitles(script, scenes, args.format)
    output += "\n[DISCLAIMER] सिंथेटिक TEST सबटाइटल्स. धार्मिक सामग्री की मानव समीक्षा अनिवार्य है.\n"
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(output)
        except OSError as exc:
            print("ERROR: could not write subtitles: %s" % exc)
            return 1
        print("WROTE subtitles: %s" % args.out)
    else:
        print(output, end="")
    return 0


# ---------------------------------------------------------------------------
# Module 6: seo-metadata — SEO titles, description, hashtags, tags generator
# ---------------------------------------------------------------------------

def _seo_metadata(topic):
    theme = (topic or "islamic").strip()
    titles = [
        "TEST: %s — Islamic Shorts" % theme,
        "TEST: जानें %s के बारे में" % theme,
        "TEST: %s पर एक छोटा वीडियो" % theme,
    ]
    description = ("यह एक सिंथेटिक TEST वीडियो है जो %s विषय पर आधारित है. "
                   "कोई कुरान या हदीस का हवाला नहीं दिया गया है. "
                   "धार्मिक सामग्री की मानव समीक्षा अनिवार्य है." % theme)
    hashtags = ["#TEST", "#IslamicShorts", "#" + theme.replace(" ", "")]
    tags = ["test", "islamic", "shorts", theme.lower()]
    return {
        "titles": titles,
        "description": description,
        "hashtags": hashtags,
        "tags": tags,
    }


def cmd_seo_metadata(args):
    meta = _seo_metadata(args.topic)
    lines = []
    lines.append("SEO METADATA (TEST data — no religious references invented)")
    lines.append("Topic: %s" % args.topic)
    lines.append("")
    lines.append("Title options:")
    for t in meta["titles"]:
        lines.append("  - %s" % t)
    lines.append("")
    lines.append("Description:")
    lines.append("  %s" % meta["description"])
    lines.append("")
    lines.append("Hashtags: %s" % " ".join(meta["hashtags"]))
    lines.append("Tags: %s" % ", ".join(meta["tags"]))
    lines.append("")
    lines.append("[DISCLAIMER] सिंथेटिक TEST डेटा. धार्मिक सामग्री की मानव समीक्षा अनिवार्य है.")
    output = "\n".join(lines) + "\n"
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(output)
        except OSError as exc:
            print("ERROR: could not write metadata: %s" % exc)
            return 1
        print("WROTE SEO metadata: %s" % args.out)
    else:
        print(output, end="")
    return 0


# ---------------------------------------------------------------------------
# Module 7: export-checklist — 9:16, 1080x1920 Full HD export checklist
# ---------------------------------------------------------------------------

EXPORT_CHECKLIST_ITEMS = [
    ("Resolution", "1080x1920 (Full HD vertical)"),
    ("Aspect Ratio", "9:16"),
    ("Codec", "H.264 / HEVC"),
    ("Frame Rate", "30 fps (or 60 fps)"),
    ("Bitrate", "8-12 Mbps recommended"),
    ("Audio", "AAC, 128 kbps or higher"),
    ("Format", "MP4"),
    ("Safe Zones", "Keep text away from top/bottom edges"),
    ("Duration", "Under 60 seconds for Shorts"),
]


def _export_checklist():
    return list(EXPORT_CHECKLIST_ITEMS)


def cmd_export_checklist(args):
    items = _export_checklist()
    lines = []
    lines.append("EXPORT CHECKLIST — 9:16, 1080x1920 Full HD (TEST data)")
    lines.append("")
    for name, value in items:
        lines.append("[ ] %s: %s" % (name, value))
    lines.append("")
    lines.append("[DISCLAIMER] सिंथेटिक TEST चेकलिस्ट. अंतिम निर्यात से पहले मानव समीक्षा अनिवार्य है.")
    output = "\n".join(lines) + "\n"
    if args.out:
        try:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(output)
        except OSError as exc:
            print("ERROR: could not write checklist: %s" % exc)
            return 1
        print("WROTE export checklist: %s" % args.out)
    else:
        print(output, end="")
    return 0


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None):
    # Ensure Hindi/Unicode output works on Windows consoles (cp1252 default).
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(description="YouTube Channel Growth & Video Creation Workflow (Phase 4).")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser(
        "analytics-dashboard",
        help="summarize a manually exported YouTube Studio CSV (read-only, no API)")
    p.add_argument("csv", help="path to YouTube Studio analytics CSV export")
    p.add_argument("--format", choices=["table", "html"], default="table", help="output format")
    p.add_argument("--out", help="write HTML report to this file (implies --format html)")
    p.set_defaults(func=cmd_analytics_dashboard)

    pt = sub.add_parser("performance-track", help="maintain a local video performance ledger")
    pt_sub = pt.add_subparsers(dest="pt_command", required=True)
    pt_list = pt_sub.add_parser("list", help="list ledger entries")
    pt_list.add_argument("csv", help="path to performance ledger CSV")
    pt_list.set_defaults(func=cmd_performance_list)
    pt_val = pt_sub.add_parser("validate", help="validate a performance ledger CSV")
    pt_val.add_argument("csv", help="path to performance ledger CSV")
    pt_val.set_defaults(func=cmd_performance_validate)
    pt_add = pt_sub.add_parser("add", help="append an entry to the ledger")
    pt_add.add_argument("csv", help="path to performance ledger CSV")
    pt_add.add_argument("--video-id", required=True)
    pt_add.add_argument("--title", default="")
    pt_add.add_argument("--publish-date", default="")
    pt_add.add_argument("--views", type=float, default=None)
    pt_add.add_argument("--watch-time-hours", type=float, default=None, dest="watch_time_hours")
    pt_add.add_argument("--subscribers-gained", type=float, default=None, dest="subscribers_gained")
    pt_add.add_argument("--likes", type=float, default=None)
    pt_add.add_argument("--comments", type=float, default=None)
    pt_add.add_argument("--impressions", type=float, default=None)
    pt_add.add_argument("--ctr-percent", type=float, default=None, dest="ctr_percent")
    pt_add.add_argument("--avg-view-duration-sec", type=float, default=None, dest="avg_view_duration_sec")
    pt_add.add_argument("--is-shorts", default="", dest="is_shorts")
    pt_add.add_argument("--notes", default="")
    pt_add.set_defaults(func=cmd_performance_add)

    # Module 3: shorts-script
    p3 = sub.add_parser("shorts-script", help="generate a Hindi Islamic Shorts script (TEST data)")
    p3.add_argument("--topic", default="gratitude", help="script topic (generic Islamic theme only)")
    p3.add_argument("--duration-seconds", type=int, default=60, help="target duration in seconds")
    p3.add_argument("--out", help="write script to this file instead of stdout")
    p3.set_defaults(func=cmd_shorts_script)

    # Module 4: scene-prompts (alias: video-prompts)
    p4 = sub.add_parser("scene-prompts", aliases=["video-prompts"], help="generate scene-by-scene AI video prompts (TEST data)")
    p4.add_argument("--script", help="path to script JSON file (from shorts-script --out as JSON)")
    p4.add_argument("--topic", default="gratitude", help="topic if generating script on the fly")
    p4.add_argument("--duration-seconds", type=int, default=60, help="target duration in seconds")
    p4.add_argument("--scenes", type=int, default=4, help="number of scenes")
    p4.add_argument("--out", help="write prompts to this file instead of stdout")
    p4.set_defaults(func=cmd_scene_prompts)

    # Module 5: vo-subtitles (alias: subtitles)
    p5 = sub.add_parser("vo-subtitles", aliases=["subtitles"], help="generate Hindi VO reading list + SRT/VTT subtitles (TEST data)")
    p5.add_argument("--script", help="path to script JSON file")
    p5.add_argument("--topic", default="gratitude", help="topic if generating script on the fly")
    p5.add_argument("--duration-seconds", type=int, default=60, help="target duration in seconds")
    p5.add_argument("--scenes", type=int, default=4, help="number of scenes/subtitle blocks")
    p5.add_argument("--format", choices=["srt", "vtt"], default="srt", help="subtitle format")
    p5.add_argument("--out", help="write subtitles to this file instead of stdout")
    p5.set_defaults(func=cmd_vo_subtitles)

    # Module 6: seo-metadata
    p6 = sub.add_parser("seo-metadata", help="generate SEO titles, description, hashtags, tags (TEST data)")
    p6.add_argument("--topic", default="islamic", help="SEO topic")
    p6.add_argument("--out", help="write metadata to this file instead of stdout")
    p6.set_defaults(func=cmd_seo_metadata)

    # Module 7: export-checklist
    p7 = sub.add_parser("export-checklist", help="9:16, 1080x1920 Full HD export checklist (TEST data)")
    p7.add_argument("--out", help="write checklist to this file instead of stdout")
    p7.set_defaults(func=cmd_export_checklist)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
