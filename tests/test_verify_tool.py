import ast
import hashlib
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from verify_tool import run_verify  # noqa: E402

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples", "demo")
TOOLS = os.path.join(os.path.dirname(__file__), "..", "tools")

DEMO_SOURCES = os.path.join(EXAMPLES, "sources.csv")
DEMO_DRAFT = os.path.join(EXAMPLES, "draft.md")
DEMO_LEDGER = os.path.join(EXAMPLES, "ledger.csv")
DEMO_DRAFT_ID = "TEST-DRAFT-001"

SOURCE_CSV = """source_id,source_type,collection,reference,arabic_text_ref,translation_id,translator,edition,publisher,url,retrieved_at,content_hash,verification_status,reviewer,reviewed_at,evidence
TEST-QURAN-001,quran,,2:255,TEST-ARABIC-001,TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher,https://example.test/quran/2:255,2026-01-01,abc123def456,verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-001
TEST-HADITH-001,hadith,Test Collection,Book 1, Hadith 1,,,Test Translator,TEST-EDITION,Test Publisher,https://example.test/hadith/1,2026-01-01,789xyz012,verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-002
"""

DRAFT_MD = """# Draft TEST-DRAFT-001

This is a synthetic draft for testing the verification engine only. It contains
no real religious quotations or claims.

References: [SRC:TEST-QURAN-001] and [SRC:TEST-HADITH-001].

## Disclaimer

This draft is educational planning material. It is not a fatwa or authoritative
religious ruling. Consult qualified scholars for matters of religious practice.
"""

LEDGER_CSV = """ledger_id,entry_type,source_id,draft_id,reference,status,checker,check_date,result,reviewer,review_date,evidence,notes
LEDGER-001,draft_review,,TEST-DRAFT-001,TEST-QURAN-001|TEST-HADITH-001,verified,Test Checker,2026-01-02,pass,Test Reviewer,2026-01-03,TEST-EVIDENCE-001,Demo approval
"""


def write_temp(content, suffix=".csv"):
    fd, path = tempfile.mkstemp(suffix=suffix, text=True)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(content)
    return path


class VerifyToolTests(unittest.TestCase):

    def test_01_demo_inputs_pass(self):
        code, text = run_verify(DEMO_SOURCES, DEMO_DRAFT, DEMO_LEDGER, DEMO_DRAFT_ID)
        self.assertEqual(code, 0)
        self.assertIn("ALL CHECKS PASSED", text)

    def test_02_missing_source_record_blocked(self):
        draft = DRAFT_MD.replace("[SRC:TEST-HADITH-001]", "[SRC:TEST-MISSING-999]")
        src = write_temp(SOURCE_CSV)
        dr = write_temp(draft, suffix=".md")
        led = write_temp(LEDGER_CSV)
        try:
            code, text = run_verify(src, dr, led, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertIn("DO NOT PUBLISH", text)
            self.assertTrue(any("DRAFT-08" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, led):
                os.remove(p)

    def test_03_missing_evidence_blocked(self):
        led = LEDGER_CSV.replace(",TEST-EVIDENCE-001,Demo approval", ",,Demo approval")
        src = write_temp(SOURCE_CSV)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(led)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("APPROVAL-12" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_04_missing_reviewer_blocked(self):
        led = LEDGER_CSV.replace(",Test Reviewer,2026-01-03,", ",,2026-01-03,")
        src = write_temp(SOURCE_CSV)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(led)
        try:
            code, _ = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_05_missing_review_date_blocked(self):
        led = LEDGER_CSV.replace(",Test Reviewer,2026-01-03,TEST-EVIDENCE-001",
                                 ",Test Reviewer,,TEST-EVIDENCE-001")
        src = write_temp(SOURCE_CSV)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(led)
        try:
            code, _ = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_06_unverified_source_state_blocked(self):
        sources = SOURCE_CSV.replace(",verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-001",
                                     ",unverified,Test Reviewer,2026-01-02,TEST-EVIDENCE-001", 1)
        src = write_temp(sources)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(LEDGER_CSV)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("DRAFT-09" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_07_invalid_src_token_blocked(self):
        draft = DRAFT_MD + "\nBad: [SRC:   ]\n"
        src = write_temp(SOURCE_CSV)
        dr = write_temp(draft, suffix=".md")
        ledger = write_temp(LEDGER_CSV)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("DRAFT-07" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_08_invalid_date_blocked(self):
        sources = SOURCE_CSV.replace("2026-01-01,abc123def456", "not-a-date,abc123def456", 1)
        src = write_temp(sources)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(LEDGER_CSV)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("SRC-05" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_09_missing_disclaimer_blocked(self):
        draft = DRAFT_MD.replace("It is not a fatwa or authoritative", "It is fine to publish")
        src = write_temp(SOURCE_CSV)
        dr = write_temp(draft, suffix=".md")
        ledger = write_temp(LEDGER_CSV)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("DRAFT-10" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_10_ledger_header_mismatch_blocked(self):
        led = "ledger_id,entry_type,draft_id\nLEDGER-001,draft_review,TEST-DRAFT-001\n"
        src = write_temp(SOURCE_CSV)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(led)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("LEDGER-11" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_11_duplicate_source_id_blocked(self):
        sources = (SOURCE_CSV +
                   "TEST-QURAN-001,quran,,2:256,,TEST-TRANS-001,Test Translator,TEST-EDITION,Test Publisher,"
                   "https://example.test/quran/2:256,2026-01-01,zzz,verified,Test Reviewer,2026-01-02,TEST-EVIDENCE-003\n")
        src = write_temp(sources)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(LEDGER_CSV)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("SRC-02" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_12_last_row_overrides_approval_blocked(self):
        led = (LEDGER_CSV +
               "LEDGER-002,draft_review,,TEST-DRAFT-001,TEST-QURAN-001,removed,Test Checker,2026-01-04,"
               "fail,Test Reviewer,2026-01-04,TEST-EVIDENCE-004,Withdrawn\n")
        src = write_temp(SOURCE_CSV)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(led)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("APPROVAL-13" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_13_no_approval_blocked(self):
        led = "ledger_id,entry_type,source_id,draft_id,reference,status,checker,check_date,result,reviewer,review_date,evidence,notes\n"
        src = write_temp(SOURCE_CSV)
        dr = write_temp(DRAFT_MD, suffix=".md")
        ledger = write_temp(led)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("APPROVAL-12" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)

    def test_14_no_network_imports(self):
        tool_path = os.path.join(TOOLS, "verify_tool.py")
        with open(tool_path, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        forbidden = {"socket", "urllib", "requests", "http.client"}
        found = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    found.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    found.add(node.module.split(".")[0])
        self.assertFalse(forbidden & found,
                         "network imports found: %s" % (forbidden & found))

    def test_15_inputs_unchanged_after_run(self):
        paths = [DEMO_SOURCES, DEMO_DRAFT, DEMO_LEDGER]
        def digest(p):
            with open(p, "rb") as fh:
                return hashlib.sha256(fh.read()).hexdigest()
        before = {p: digest(p) for p in paths}
        run_verify(DEMO_SOURCES, DEMO_DRAFT, DEMO_LEDGER, DEMO_DRAFT_ID)
        after = {p: digest(p) for p in paths}
        self.assertEqual(before, after)

    def test_16_draft_id_missing_from_draft_blocked(self):
        draft = DRAFT_MD.replace("TEST-DRAFT-001", "OTHER-DRAFT")
        src = write_temp(SOURCE_CSV)
        dr = write_temp(draft, suffix=".md")
        ledger = write_temp(LEDGER_CSV)
        try:
            code, text = run_verify(src, dr, ledger, DEMO_DRAFT_ID)
            self.assertEqual(code, 1)
            self.assertTrue(any("DRAFT-10" in line for line in text.splitlines()))
        finally:
            for p in (src, dr, ledger):
                os.remove(p)


if __name__ == "__main__":
    unittest.main()
