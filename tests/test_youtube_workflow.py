#!/usr/bin/env python3
"""Tests for tools/youtube_workflow.py — Module 1: analytics dashboard."""

import contextlib
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from youtube_workflow import main  # noqa: E402

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples", "youtube", "analytics", "exports")
DEMO_EXPORT = os.path.join(EXAMPLES, "demo_studio_export.csv")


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


class AnalyticsDashboardTests(unittest.TestCase):

    def test_demo_export_parses_and_totals(self):
        code, out, _err = run_cli(["analytics-dashboard", DEMO_EXPORT])
        self.assertEqual(code, 0)
        self.assertIn("TOTALS: videos=3 views=4950", out)
        self.assertIn("watch(h)=29.75", out)
        self.assertIn("subscribers=44", out)

    def test_ctr_not_doubled(self):
        code, out, _err = run_cli(["analytics-dashboard", DEMO_EXPORT])
        self.assertEqual(code, 0)
        # Studio export values are already percentages (4.20 = 4.20%).
        self.assertIn("4.20", out)
        self.assertNotIn("420.00", out)

    def test_missing_file_blocked(self):
        code, _out, _err = run_cli(
            ["analytics-dashboard", os.path.join(EXAMPLES, "does-not-exist.csv")]
        )
        self.assertEqual(code, 1)

    def test_html_export_writes_file(self):
        fd, path = tempfile.mkstemp(suffix=".html")
        os.close(fd)
        try:
            code, out, _err = run_cli([
                "analytics-dashboard", DEMO_EXPORT, "--format", "html", "--out", path,
            ])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))
            with open(path, "r", encoding="utf-8") as fh:
                content = fh.read()
            self.assertIn("<!DOCTYPE html>", content)
            self.assertIn("TEST-VIDEO-001", content)
            self.assertIn("TOTALS (3 videos)", content)
        finally:
            os.remove(path)

    def test_empty_csv_no_rows(self):
        fd, path = tempfile.mkstemp(suffix=".csv", text=True)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write("Video title,Views\n")
            code, out, _err = run_cli(["analytics-dashboard", path])
            self.assertEqual(code, 0)
            self.assertIn("videos=0", out)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
