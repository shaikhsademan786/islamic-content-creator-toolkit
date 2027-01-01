#!/usr/bin/env python3
"""
source_metadata.py — Source Metadata Management CLI (Phase 3A).

Validates, lists, and deduplicates source-metadata CSV files for the
Islamic Content Creator Toolkit.

A source-metadata CSV has 18 columns: the 16 source columns from
tools/verify_tool.py (SOURCE_COLUMNS, columns 1-16) plus metadata_status
and metadata_last_updated (columns 17-18). A file that passes validation
can be consumed directly by verify_tool.py --sources; the two extra columns
are ignored by the verification engine.

This tool:

  * never writes to any input file,
  * never connects to the network,
  * never decides whether a religious claim is true or authentic.

Validation rules V-01 through V-13 are enforced by validate(). Exit codes:

    0 — all checks passed (warnings may still be printed)
    1 — blocking validation failure (DO NOT PUBLISH)
    2 — command-line usage error
"""

import argparse
import csv
import os
import re
import sys
from datetime import date

SOURCE_COLUMNS = [
    "source_id",
    "source_type",
    "collection",
    "reference",
    "arabic_text_ref",
    "translation_id",
    "translator",
    "edition",
    "publisher",
    "url",
    "retrieved_at",
    "content_hash",
    "verification_status",
    "reviewer",
    "reviewed_at",
    "evidence",
]

METADATA_COLUMNS = ["metadata_status", "metadata_last_updated"]

SOURCE_TYPES = {"quran", "hadith", "scholarly", "translation"}
VERIFICATION_STATES = {
    "unverified",
    "verified",
    "needs_scholar_review",
    "disputed",
    "removed",
}
METADATA_STATUSES = {"draft", "submitted", "reviewed", "superseded"}

ISO_DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
OFFLINE_URL_PREFIXES = ("file://", "offline:", "local:")


def _nonempty(value):
    return value is not None and str(value).strip() != ""


def is_iso_date(value):
    """True only for a non-empty YYYY-MM-DD that date.fromisoformat accepts."""
    if not _nonempty(value):
        return False
    v = str(value).strip()
    if not ISO_DATE_RE.match(v):
        return False
    try:
        date.fromisoformat(v)
    except ValueError:
        return False
    return True


def is_acceptable_url(value):
    if not _nonempty(value):
        return False
    v = str(value).strip()
    low = v.lower()
    if low.startswith(OFFLINE_URL_PREFIXES):
        return True
    if low.startswith("http://") or low.startswith("https://"):
        rest = v.split("://", 1)[1] if "://" in v else v
        host = rest.split("/", 1)[0]
        return host != "" and "." in host
    return False


def read_metadata(path):
    """Return (records, errors). records is a list of (row_num, row) tuples."""
    errors = []
    records = []
    if not os.path.isfile(path):
        errors.append("metadata CSV not found: %s" % path)
        return records, errors
    try:
        with open(path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                errors.append("metadata CSV is empty or has no header row")
                return records, errors
            missing = [c for c in SOURCE_COLUMNS if c not in reader.fieldnames]
            if missing:
                errors.append(
                    "metadata CSV missing required columns: %s"
                    % ", ".join(missing)
                )
            for row_num, row in enumerate(reader, start=2):
                records.append((row_num, row))
    except OSError as exc:
        errors.append("could not read metadata CSV: %s" % exc)
    return records, errors


def validate(records, check_near_duplicates=True):
    """Return (errors, warnings) for rules V-01 through V-13.

    V-01 and V-02 are reported by read_metadata() before this function runs.
    V-03 through V-12 produce errors. V-13 near-duplicates produce warnings
    only and never block validation.
    """
    errors = []
    warnings = []
    seen_ids = {}
    seen_pairs = {}  # (source_type, reference) -> (source_id, row_num) of first row

    for row_num, row in records:
        sid = (row.get("source_id") or "").strip()
        row_tag = "row %d" % row_num
        if sid:
            row_tag = "row %d (%s)" % (row_num, sid)

        # --- V-03: source_id non-empty and unique ---------------------------
        if sid == "":
            errors.append("%s: V-03 empty source_id" % row_tag)
            continue
        if sid in seen_ids:
            errors.append(
                "%s: V-03 duplicate source_id %r (first seen at row %d)"
                % (row_tag, sid, seen_ids[sid])
            )
        else:
            seen_ids[sid] = row_num

        # --- V-04: required fields non-empty --------------------------------
        mandatory = [c for c in SOURCE_COLUMNS if c != "arabic_text_ref"]
        for field in mandatory:
            if not _nonempty(row.get(field)):
                errors.append(
                    "%s: V-04 empty required field '%s'" % (row_tag, field)
                )
        if (row.get("source_type") or "").strip().lower() == "quran":
            if not _nonempty(row.get("arabic_text_ref")):
                errors.append(
                    "%s: V-04 empty required field 'arabic_text_ref' for quran"
                    % row_tag
                )

        # --- V-05: source_type enum -----------------------------------------
        st = (row.get("source_type") or "").strip().lower()
        if st not in SOURCE_TYPES:
            errors.append("%s: V-05 invalid source_type %r" % (row_tag, st))

        # --- V-06: verification_status enum ---------------------------------
        vs = (row.get("verification_status") or "").strip().lower()
        if vs not in VERIFICATION_STATES:
            errors.append(
                "%s: V-06 invalid verification_status %r" % (row_tag, vs)
            )

        # --- V-07: metadata_status enum -------------------------------------
        ms = (row.get("metadata_status") or "").strip().lower()
        if ms not in METADATA_STATUSES:
            errors.append(
                "%s: V-07 invalid metadata_status %r" % (row_tag, ms)
            )

        # --- V-08: retrieved_at valid ISO date ------------------------------
        if not is_iso_date(row.get("retrieved_at")):
            errors.append(
                "%s: V-08 invalid retrieved_at %r"
                % (row_tag, row.get("retrieved_at"))
            )

        # --- V-09: metadata_last_updated valid ISO date ---------------------
        if not is_iso_date(row.get("metadata_last_updated")):
            errors.append(
                "%s: V-09 invalid metadata_last_updated %r"
                % (row_tag, row.get("metadata_last_updated"))
            )

        # --- V-10: reviewed_at valid ISO date when present ------------------
        ra = (row.get("reviewed_at") or "").strip()
        if ra != "" and not is_iso_date(row.get("reviewed_at")):
            errors.append(
                "%s: V-10 invalid reviewed_at %r"
                % (row_tag, row.get("reviewed_at"))
            )

        # --- V-11: url acceptable -------------------------------------------
        if not is_acceptable_url(row.get("url")):
            errors.append(
                "%s: V-11 unacceptable url %r" % (row_tag, row.get("url"))
            )

        # --- V-12: content_hash non-empty -----------------------------------
        if not _nonempty(row.get("content_hash")):
            errors.append("%s: V-12 empty content_hash" % row_tag)

        # --- V-13: near-duplicate (warning only) ----------------------------
        if check_near_duplicates and st and (row.get("reference") or "").strip():
            key = (st, (row.get("reference") or "").strip())
            if key in seen_pairs and seen_pairs[key][0] != sid:
                warnings.append(
                    "%s: V-13 near-duplicate of first row %d (source_id %r): "
                    "source_type=%r reference=%r (current source_id %r)"
                    % (
                        row_tag,
                        seen_pairs[key][1],
                        seen_pairs[key][0],
                        st,
                        row.get("reference"),
                        sid,
                    )
                )
            else:
                seen_pairs.setdefault(key, (sid, row_num))

    return errors, warnings


# --- Subcommands -----------------------------------------------------------

def cmd_validate(args):
    records, errors = read_metadata(args.csv)
    for e in errors:
        print("ERROR: %s" % e)
    if errors:
        print("RESULT: DO NOT PUBLISH — %d validation error(s)." % len(errors))
        return 1
    errs, warns = validate(records)
    for e in errs:
        print("ERROR: %s" % e)
    for w in warns:
        print("WARNING: %s" % w)
    if errs:
        print("RESULT: DO NOT PUBLISH — %d validation error(s)." % len(errs))
        return 1
    if warns:
        print("RESULT: PASSED WITH WARNINGS — %d warning(s)." % len(warns))
    else:
        print("RESULT: ALL CHECKS PASSED.")
    return 0


def cmd_list(args):
    records, errors = read_metadata(args.csv)
    for e in errors:
        print("ERROR: %s" % e)
    if errors:
        return 1
    print(
        "source_id | source_type | reference | metadata_status | metadata_last_updated"
    )
    print("-" * 74)
    for _row_num, row in records:
        print(
            "%s | %s | %s | %s | %s"
            % (
                (row.get("source_id") or "").strip(),
                (row.get("source_type") or "").strip(),
                (row.get("reference") or "").strip(),
                (row.get("metadata_status") or "").strip(),
                (row.get("metadata_last_updated") or "").strip(),
            )
        )
    print("%d record(s)." % len(records))
    return 0


def cmd_dedupe(args):
    records, errors = read_metadata(args.csv)
    for e in errors:
        print("ERROR: %s" % e)
    if errors:
        return 1
    errors = []
    warnings = []
    seen_ids = {}
    seen_pairs = {}  # (source_type, reference) -> (source_id, row_num)
    for row_num, row in records:
        sid = (row.get("source_id") or "").strip()
        st = (row.get("source_type") or "").strip().lower()
        ref = (row.get("reference") or "").strip()
        row_tag = "row %d" % row_num
        if sid:
            row_tag = "row %d (%s)" % (row_num, sid)
        if sid:
            if sid in seen_ids:
                errors.append(
                    "%s: exact duplicate source_id %r (first at row %d)"
                    % (row_tag, sid, seen_ids[sid])
                )
            else:
                seen_ids[sid] = row_num
        if args.warn and st and ref:
            key = (st, ref)
            if key in seen_pairs and seen_pairs[key][0] != sid:
                warnings.append(
                    "%s: near-duplicate of row %d (source_id %r): "
                    "source_type=%r reference=%r (current source_id %r)"
                    % (
                        row_tag,
                        seen_pairs[key][1],
                        seen_pairs[key][0],
                        st,
                        ref,
                        sid,
                    )
                )
            else:
                seen_pairs.setdefault(key, (sid, row_num))
    for e in errors:
        print("ERROR: %s" % e)
    for w in warnings:
        print("WARNING: %s" % w)
    if errors:
        print(
            "RESULT: BLOCKING DUPLICATES FOUND — %d error(s)." % len(errors)
        )
        return 1
    if warnings:
        print(
            "RESULT: NEAR-DUPLICATES REPORTED — %d warning(s), none blocking."
            % len(warnings)
        )
    else:
        print("RESULT: NO DUPLICATES FOUND.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Source Metadata Management CLI (Phase 3A).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser(
        "validate", help="validate a source-metadata CSV against rules V-01..V-13")
    p_val.add_argument("csv", help="path to source-metadata CSV")
    p_val.set_defaults(func=cmd_validate)

    p_lst = sub.add_parser("list", help="list records in a source-metadata CSV")
    p_lst.add_argument("csv", help="path to source-metadata CSV")
    p_lst.set_defaults(func=cmd_list)

    p_dup = sub.add_parser(
        "dedupe", help="detect exact and near-duplicate records")
    p_dup.add_argument("csv", help="path to source-metadata CSV")
    p_dup.add_argument(
        "--warn",
        action="store_true",
        help="report near-duplicate warnings (same source_type + reference, "
        "different source_id); warnings never block",
    )
    p_dup.set_defaults(func=cmd_dedupe)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())