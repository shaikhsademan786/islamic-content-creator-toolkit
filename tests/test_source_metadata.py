import contextlib
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from source_metadata import (  # noqa: E402
    main,
    read_metadata,
    validate,
)

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples", "demo", "metadata")
VALID_META = os.path.join(EXAMPLES, "sources_meta.csv")
BLOCKED_META = os.path.join(EXAMPLES, "blocked", "blocked_meta.csv")
NEAR_DUP_META = os.path.join(EXAMPLES, "blocked", "near_duplicate_meta.csv")

HEADER = (
    "source_id,source_type,collection,reference,arabic_text_ref,"
    "translation_id,translator,edition,publisher,url,retrieved_at,"
    "content_hash,verification_status,reviewer,reviewed_at,evidence,"
    "metadata_status,metadata_last_updated\n"
)

ROW = (
    "TEST-QURAN-001,quran,TEST-COLLECTION,2:255,TEST-ARABIC-001,"
    "TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher,"
    "https://example.test/quran/2:255,2026-01-01,abc123def456,"
    "verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-001,reviewed,2026-01-03\n"
)

VALID_CSV = HEADER + ROW


def write_temp(content, suffix=".csv"):
    fd, path = tempfile.mkstemp(suffix=suffix, text=True)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(content)
    return path


def run_cli(argv):
    stdout = io.StringIO()
    stderr = io.StringIO()
    code = 0
    try:
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(argv)
    except SystemExit as exc:
        code = int(exc.code or 0)
    return code, stdout.getvalue(), stderr.getvalue()


class SourceMetadataTests(unittest.TestCase):

    def test_01_valid_metadata_demo_passes(self):
        code, out, _err = run_cli(["validate", VALID_META])
        self.assertEqual(code, 0)
        self.assertIn("ALL CHECKS PASSED", out)

    def test_02_missing_file_blocked(self):
        code, _out, _err = run_cli(
            ["validate", os.path.join(EXAMPLES, "does-not-exist.csv")]
        )
        self.assertEqual(code, 1)

    def test_03_missing_required_columns_blocked(self):
        bad = "source_id,source_type\nTEST-001,quran\n"
        path = write_temp(bad)
        try:
            code, _out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
        finally:
            os.remove(path)

    def test_04_empty_source_id_blocked(self):
        bad = HEADER + ",hadith,Test Collection,Book 1 Hadith 1,," \
                       "TEST-TRANS-002,Test Translator,TEST-EDITION,Test Publisher," \
                       "https://example.test/hadith/1,2026-01-01,789xyz012," \
                       "verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-002,draft,2026-01-03\n"
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-03" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_05_duplicate_source_id_blocked(self):
        bad = HEADER + ROW + ROW
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-03" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_06_missing_required_field_blocked(self):
        bad = HEADER + "TEST-REQ-001,quran,TEST-COLLECTION,2:255,TEST-ARABIC-001," \
                       "TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher," \
                       ",2026-01-01,abc123def456,verified,Test Reviewer," \
                       "2026-01-02,TEST-EVIDENCE-001,draft,2026-01-03\n"
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-04" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_07_invalid_source_type_blocked(self):
        bad = HEADER + "TEST-TYPE-001,fiqh,TEST-COLLECTION,2:255,TEST-ARABIC-001," \
                       "TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher," \
                       "https://example.test/quran/2:255,2026-01-01,abc123def456," \
                       "verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-001,draft,2026-01-03\n"
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-05" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_08_invalid_metadata_status_blocked(self):
        bad = HEADER + "TEST-STAT-001,quran,TEST-COLLECTION,2:255,TEST-ARABIC-001," \
                       "TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher," \
                       "https://example.test/quran/2:255,2026-01-01,abc123def456," \
                       "verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-001,pending,2026-01-03\n"
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-07" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_09_invalid_date_blocked(self):
        bad = HEADER + "TEST-DATE-001,quran,TEST-COLLECTION,2:255,TEST-ARABIC-001," \
                       "TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher," \
                       "https://example.test/quran/2:255,not-a-date,abc123def456," \
                       "verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-001,draft,2026-01-03\n"
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-08" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_10_invalid_url_blocked(self):
        bad = HEADER + "TEST-URL-001,quran,TEST-COLLECTION,2:255,TEST-ARABIC-001," \
                       "TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher," \
                       "not-a-url,2026-01-01,abc123def456,verified,Test Reviewer," \
                       "2026-01-02,TEST-EVIDENCE-001,draft,2026-01-03\n"
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-11" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_11_empty_content_hash_blocked(self):
        bad = HEADER + "TEST-HASH-001,quran,TEST-COLLECTION,2:255,TEST-ARABIC-001," \
                       "TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher," \
                       "https://example.test/quran/2:255,2026-01-01,,verified," \
                       "Test Reviewer,2026-01-02,TEST-EVIDENCE-001,draft,2026-01-03\n"
        path = write_temp(bad)
        try:
            code, out, _err = run_cli(["validate", path])
            self.assertEqual(code, 1)
            self.assertTrue(any("V-12" in line for line in out.splitlines()))
        finally:
            os.remove(path)

    def test_12_blocked_meta_demo_exits_1(self):
        code, out, _err = run_cli(["validate", BLOCKED_META])
        self.assertEqual(code, 1)
        self.assertIn("DO NOT PUBLISH", out)

    def test_13_near_duplicate_demo_warns_without_blocking(self):
        code, out, _err = run_cli(["validate", NEAR_DUP_META])
        self.assertEqual(code, 0)
        self.assertTrue(
            any("near-duplicate" in line.lower() for line in out.splitlines())
        )


if __name__ == "__main__":
    unittest.main()