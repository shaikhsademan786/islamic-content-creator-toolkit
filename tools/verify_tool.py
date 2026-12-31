#!/usr/bin/env python3
"""
verify_tool.py — Minimal local-first deterministic verification engine.

Phase 2 of the Islamic Content Creator Toolkit.

Reads three local input files and prints a plain-text report. It:

  * never writes to any input file,
  * never connects to the network,
  * never publishes or exports anything,
  * never decides whether a religious claim is true or authentic.

It only checks that source records exist, every draft reference resolves to a
verified source, and a documented human approval (reviewer, review date, and
evidence) is recorded in the ledger for the draft.

Any failure — missing inputs, missing records, missing references, or missing
human approval — results in DO NOT PUBLISH (exit code 1).

Windows PowerShell usage:

    python tools\\verify_tool.py ^
        --sources examples\\demo\\sources.csv ^
        --draft examples\\demo\\draft.md ^
        --ledger ledger\\verification-ledger.csv ^
        --draft-id TEST-DRAFT-001

Exit codes:
    0 — all checks passed (does NOT mean content is religiously true/authentic)
    1 — DO NOT PUBLISH (any failure, missing input, or missing human approval)
    2 — command-line usage error
"""

import argparse
import csv
import os
import re
import sys
from datetime import date
# (no urllib import — keep network-free)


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

SOURCE_TYPES = {"quran", "hadith", "scholarly", "translation"}
VERIFICATION_STATES = {
    "unverified",
    "verified",
    "needs_scholar_review",
    "disputed",
    "removed",
}

LEDGER_COLUMNS = [
    "ledger_id",
    "entry_type",
    "source_id",
    "draft_id",
    "reference",
    "status",
    "checker",
    "check_date",
    "result",
    "reviewer",
    "review_date",
    "evidence",
    "notes",
]

DISCLAIMER_MARKER = "not a fatwa"
SRC_TOKEN_RE = re.compile(r"\[SRC:([^\]]*)\]")
ISO_DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
OFFLINE_URL_PREFIXES = ("file://", "offline:", "local:")

BLOCKING_STATUSES = {"fail", "disputed", "removed", "needs_scholar_review"}


class Report:
    """Collects check results and renders the final text report."""

    def __init__(self):
        self.checks = []  # list of (code, ok, message, detail)
        self.failed = 0

    def add(self, code, ok, message, detail=""):
        self.checks.append((code, bool(ok), message, detail))
        if not ok:
            self.failed += 1

    def render(self):
        lines = []
        lines.append("=" * 68)
        lines.append("VERIFICATION ENGINE REPORT")
        lines.append("=" * 68)
        lines.append("")
        lines.append("Safety notice: this engine checks records and human approval only.")
        lines.append("It does NOT verify religious truth, authenticity, translation,")
        lines.append("Hadith grading, or scholarly claims. Final religious judgment")
        lines.append("rests with qualified human reviewers.")
        lines.append("")
        lines.append("Checks performed: %d" % len(self.checks))
        lines.append("Checks passed:    %d" % (len(self.checks) - self.failed))
        lines.append("Checks failed:    %d" % self.failed)
        lines.append("")
        lines.append("-" * 68)
        lines.append("INDIVIDUAL CHECKS")
        lines.append("-" * 68)
        for code, ok, message, detail in self.checks:
            status = "PASS" if ok else "FAIL"
            lines.append("  [%s] %s — %s" % (status, code, message))
            for dline in detail.splitlines():
                lines.append("        %s" % dline)
        lines.append("")
        lines.append("=" * 68)
        if self.failed:
            lines.append("RESULT: DO NOT PUBLISH — %d check(s) failed." % self.failed)
            lines.append("        Fix the failures above and re-run.")
        else:
            lines.append("RESULT: ALL CHECKS PASSED.")
            lines.append("        Records and human approval are present. This does not")
            lines.append("        certify religious truth or authenticity.")
        lines.append("=" * 68)
        return "\n".join(lines)


def _nonempty(value):
    return value is not None and str(value).strip() != ""


def is_iso_date(value):
    if not _nonempty(value):
        return False
    if not ISO_DATE_RE.match(str(value).strip()):
        return False
    try:
        date.fromisoformat(str(value).strip())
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


def read_source_records(path):
    """Return (records, errors). records is a list of (row_num, row) tuples."""
    errors = []
    records = []
    if not os.path.isfile(path):
        errors.append("source file not found: %s" % path)
        return records, errors
    try:
        with open(path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                errors.append("source CSV is empty or has no header row")
                return records, errors
            missing = [c for c in SOURCE_COLUMNS if c not in reader.fieldnames]
            if missing:
                errors.append("source CSV missing columns: %s" % ", ".join(missing))
            for row_num, row in enumerate(reader, start=2):
                records.append((row_num, row))
    except OSError as exc:
        errors.append("could not read source CSV: %s" % exc)
    return records, errors


def read_ledger(path):
    """Return (rows, errors). rows is a list of (index, row) tuples."""
    errors = []
    rows = []
    if not os.path.isfile(path):
        errors.append("ledger file not found: %s" % path)
        return rows, errors
    try:
        with open(path, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                errors.append("ledger CSV is empty or has no header row")
                return rows, errors
            missing = [c for c in LEDGER_COLUMNS if c not in reader.fieldnames]
            if missing:
                errors.append("ledger CSV missing columns: %s" % ", ".join(missing))
            for idx, row in enumerate(reader):
                rows.append((idx, row))
    except OSError as exc:
        errors.append("could not read ledger CSV: %s" % exc)
    return rows, errors


def read_draft(path):
    if not os.path.isfile(path):
        return None, "draft file not found: %s" % path
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read(), None
    except OSError as exc:
        return None, "could not read draft: %s" % exc


def run_verify(sources_path, draft_path, ledger_path, draft_id):
    report = Report()

    # --- Load inputs -------------------------------------------------------
    sources, src_errors = read_source_records(sources_path)
    ledger_rows, led_errors = read_ledger(ledger_path)
    draft_text, draft_err = read_draft(draft_path)

    load_errors = list(src_errors) + list(led_errors)
    if draft_err:
        load_errors.append(draft_err)
    inputs_loaded = not load_errors

    # --- Check SRC-01: source CSV present and readable ---------------------
    report.add("SRC-01", not src_errors,
               "source CSV present and readable",
               detail="\n".join(src_errors) if src_errors else "")

    # --- Check SRC-02: source_id non-empty and unique ----------------------
    source_ids = []
    duplicate_ids = set()
    seen = set()
    empty_id_rows = []
    for row_num, row in sources:
        sid = (row.get("source_id") or "").strip()
        if sid == "":
            empty_id_rows.append(row_num)
            continue
        if sid in seen:
            duplicate_ids.add(sid)
        seen.add(sid)
        source_ids.append(sid)
    src02_detail = []
    if empty_id_rows:
        src02_detail.append("empty source_id at rows: %s" % ", ".join(map(str, empty_id_rows)))
    if duplicate_ids:
        src02_detail.append("duplicate source_id: %s" % ", ".join(sorted(duplicate_ids)))
    report.add("SRC-02", not empty_id_rows and not duplicate_ids,
               "every source_id is non-empty and unique",
               detail="\n".join(src02_detail))

    # --- Check SRC-03: required fields non-empty ---------------------------
    mandatory = [c for c in SOURCE_COLUMNS if c != "arabic_text_ref"]
    missing_field_rows = []
    for row_num, row in sources:
        row_sid = (row.get("source_id") or "").strip() or "row %d" % row_num
        for field in mandatory:
            if not _nonempty(row.get(field)):
                missing_field_rows.append((row_num, row_sid, field))
        if (row.get("source_type") or "").strip().lower() == "quran":
            if not _nonempty(row.get("arabic_text_ref")):
                missing_field_rows.append((row_num, row_sid, "arabic_text_ref"))
    src03_detail = []
    for row_num, row_sid, field in missing_field_rows:
        src03_detail.append("row %s (%s): empty required field '%s'" % (row_num, row_sid, field))
    report.add("SRC-03", not missing_field_rows,
               "all required source fields are non-empty",
               detail="\n".join(src03_detail))

    # --- Check SRC-04: source_type / verification_status enums -------------
    enum_bad_rows = []
    for row_num, row in sources:
        row_sid = (row.get("source_id") or "").strip() or "row %d" % row_num
        st = (row.get("source_type") or "").strip().lower()
        vs = (row.get("verification_status") or "").strip().lower()
        if st not in SOURCE_TYPES:
            enum_bad_rows.append((row_num, row_sid, "source_type", st))
        if vs not in VERIFICATION_STATES:
            enum_bad_rows.append((row_num, row_sid, "verification_status", vs))
    src04_detail = []
    for row_num, row_sid, field, val in enum_bad_rows:
        src04_detail.append("row %s (%s): invalid %s: %r" % (row_num, row_sid, field, val))
    report.add("SRC-04", not enum_bad_rows,
               "source_type and verification_status use allowed values",
               detail="\n".join(src04_detail))

    # --- Check SRC-05: retrieved_at / reviewed_at valid ISO dates ----------
    date_bad_rows = []
    for row_num, row in sources:
        row_sid = (row.get("source_id") or "").strip() or "row %d" % row_num
        for field in ("retrieved_at", "reviewed_at"):
            if not is_iso_date(row.get(field)):
                date_bad_rows.append((row_num, row_sid, field, row.get(field)))
    src05_detail = []
    for row_num, row_sid, field, val in date_bad_rows:
        src05_detail.append("row %s (%s): invalid date for '%s': %r" % (row_num, row_sid, field, val))
    report.add("SRC-05", not date_bad_rows,
               "retrieved_at and reviewed_at are valid ISO dates (YYYY-MM-DD)",
               detail="\n".join(src05_detail))

    # --- Check SRC-06: url acceptable and content_hash non-empty -----------
    url_bad_rows = []
    for row_num, row in sources:
        row_sid = (row.get("source_id") or "").strip() or "row %d" % row_num
        if not is_acceptable_url(row.get("url")):
            url_bad_rows.append((row_num, row_sid, "url", row.get("url")))
        if not _nonempty(row.get("content_hash")):
            url_bad_rows.append((row_num, row_sid, "content_hash", "(empty)"))
    src06_detail = []
    for row_num, row_sid, field, val in url_bad_rows:
        src06_detail.append("row %s (%s): unacceptable %s: %r" % (row_num, row_sid, field, val))
    report.add("SRC-06", not url_bad_rows,
               "url is acceptable and content_hash is non-empty",
               detail="\n".join(src06_detail))

    source_id_set = set(source_ids)

    # --- Draft loading -----------------------------------------------------
    draft_loaded = draft_text is not None

    # --- Check DRAFT-07: [SRC:id] tokens well-formed -----------------------
    bad_tokens = []
    referenced_ids = []
    if draft_loaded:
        for match in SRC_TOKEN_RE.finditer(draft_text):
            raw = match.group(1)
            if raw.strip() == "":
                bad_tokens.append("empty source id in %r" % match.group(0))
            elif any(ch.isspace() for ch in raw):
                bad_tokens.append("whitespace in source id in %r" % match.group(0))
            else:
                referenced_ids.append(raw)
    else:
        bad_tokens.append("draft could not be read")
    report.add("DRAFT-07", not bad_tokens,
               "every [SRC:id] token in the draft is well-formed",
               detail="\n".join(bad_tokens))

    # --- Check DRAFT-08: every referenced source exists --------------------
    missing_sources = [sid for sid in referenced_ids if sid not in source_id_set]
    report.add("DRAFT-08", not missing_sources,
               "every referenced source id exists in the source records",
               detail="\n".join("missing source record for [SRC:%s]" % sid for sid in missing_sources))

    # --- Check DRAFT-09: every referenced source is verified ---------------
    source_status = {}
    for row_num, row in sources:
        sid = (row.get("source_id") or "").strip()
        source_status[sid] = (row.get("verification_status") or "").strip().lower()
    unverified_sources = []
    for sid in referenced_ids:
        if sid in source_status and source_status[sid] != "verified":
            unverified_sources.append((sid, source_status[sid]))
    report.add("DRAFT-09", not unverified_sources,
               "every referenced source is in verified state",
               detail="\n".join(
                   "[SRC:%s] is %s (must be verified)" % (sid, st) for sid, st in unverified_sources))

    # --- Check DRAFT-10: draft documents draft_id + disclaimer -------------
    draft10_detail = []
    draft_id_present = False
    if draft_id:
        draft_id_present = draft_loaded and draft_id in draft_text
    if not draft_id:
        draft10_detail.append("--draft-id was not provided")
    elif not draft_loaded:
        draft10_detail.append("draft could not be read")
    elif draft_id not in draft_text:
        draft10_detail.append("draft_id %r not found in draft text" % draft_id)

    disclaimer_present = draft_loaded and DISCLAIMER_MARKER in draft_text.lower()
    if not draft_loaded:
        disclaimer_present = False
    elif DISCLAIMER_MARKER not in draft_text.lower():
        draft10_detail.append("draft does not contain the disclaimer marker '%s'" % DISCLAIMER_MARKER)

    report.add("DRAFT-10", draft_id_present and disclaimer_present,
               "draft documents its draft_id and carries the not-a-fatwa disclaimer",
               detail="\n".join(draft10_detail))

    # --- Check LEDGER-11: ledger present with required columns -------------
    report.add("LEDGER-11", not led_errors,
               "ledger CSV present with all required columns",
               detail="\n".join(led_errors) if led_errors else "")

    # --- Human approval analysis -------------------------------------------
    relevant = []  # list of (index, row) for draft_review rows matching draft_id
    for idx, row in ledger_rows:
        if (row.get("entry_type") or "").strip() != "draft_review":
            continue
        if (row.get("draft_id") or "").strip() != draft_id:
            continue
        relevant.append((idx, row))

    # --- Check APPROVAL-12: human approval present -------------------------
    appr12_detail = []
    last_approval = relevant[-1] if relevant else None
    if not draft_id:
        appr12_detail.append("--draft-id was not provided")
    elif not relevant:
        appr12_detail.append("no draft_review ledger row for draft_id %r" % draft_id)
    else:
        idx, row = last_approval
        if (row.get("status") or "").strip().lower() != "verified":
            appr12_detail.append("last review status is %r, expected 'verified'" % row.get("status"))
        if (row.get("result") or "").strip().lower() != "pass":
            appr12_detail.append("last review result is %r, expected 'pass'" % row.get("result"))
        for field in ("checker", "check_date", "reviewer", "review_date", "evidence"):
            if not _nonempty(row.get(field)):
                appr12_detail.append("last review row missing field '%s'" % field)
        if not is_iso_date(row.get("check_date")):
            appr12_detail.append("invalid check_date: %r" % row.get("check_date"))
        if not is_iso_date(row.get("review_date")):
            appr12_detail.append("invalid review_date: %r" % row.get("review_date"))
    report.add("APPROVAL-12", not appr12_detail,
               "human approval recorded: last draft_review is verified/pass with checker, date, reviewer, review date, evidence",
               detail="\n".join(appr12_detail))

    # --- Check APPROVAL-13: last-row-wins override -------------------------
    appr13_detail = []
    blocking_after = []
    if last_approval:
        last_idx = last_approval[0]
        for idx, row in ledger_rows:
            if idx <= last_idx:
                continue
            if (row.get("draft_id") or "").strip() != draft_id:
                continue
            st = (row.get("status") or "").strip().lower()
            if st in BLOCKING_STATUSES:
                blocking_after.append((idx, st))
    if blocking_after:
        appr13_detail.append(
            "a later row overrides the approval: %s" %
            ", ".join("row %d status=%r" % (i, s) for i, s in blocking_after))
    report.add("APPROVAL-13", not appr13_detail,
               "no later ledger row overrides the human approval (last-row-wins)",
               detail="\n".join(appr13_detail))

    # --- Result ------------------------------------------------------------
    code = 1 if report.failed else 0
    return code, report.render()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Minimal local-first deterministic verification engine (Phase 2).")
    parser.add_argument("--sources", required=True, help="path to source records CSV")
    parser.add_argument("--draft", required=True, help="path to content draft markdown")
    parser.add_argument("--ledger", required=True, help="path to verification ledger CSV")
    parser.add_argument("--draft-id", required=True, help="draft identifier to verify")
    args = parser.parse_args(argv)

    code, text = run_verify(args.sources, args.draft, args.ledger, args.draft_id)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
