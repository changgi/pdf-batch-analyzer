#!/usr/bin/env python3
"""분석·스캔·보고서 회귀 테스트.

    python3 -m unittest discover -s tests -v
"""

import csv
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pdfbatch.analyze import analyze_file, human_size  # noqa: E402
from pdfbatch.cli import main as cli_main  # noqa: E402
from pdfbatch.fixtures import make_fixture_folder  # noqa: E402
from pdfbatch.report import write_csv, write_html, write_json  # noqa: E402
from pdfbatch.scan import find_pdfs, scan  # noqa: E402


class FixtureCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name) / "문서"
        make_fixture_folder(cls.root)
        cls.result = scan(cls.root, workers=2)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def row(self, name):
        for r in self.result["files"]:
            if r["name"] == name:
                return r
        self.fail(f"{name} 없음")


class AnalyzeTest(FixtureCase):
    def test_text_pdf_is_digital(self):
        r = self.row("전자문서.pdf")
        self.assertEqual(r["pages"], 3)
        self.assertEqual(r["kind"], "전자문서")
        self.assertGreater(r["text_chars"], 100)
        self.assertIn(r["pdf_version"][:3], ("1.3", "1.4", "1.7"))

    def test_blank_pdf_needs_ocr(self):
        r = self.row("스캔본.pdf")
        self.assertEqual(r["pages"], 2)
        self.assertEqual(r["kind"], "스캔(OCR 필요)")
        self.assertIn("OCR 필요", r["flags"])

    def test_encrypted_is_flagged_not_failed(self):
        r = self.row("암호화.pdf")
        self.assertTrue(r["encrypted"])
        self.assertEqual(r["kind"], "암호화")
        self.assertIn("암호화", r["flags"])

    def test_corrupt_file_records_error(self):
        r = self.row("손상.pdf")
        self.assertTrue(r["errors"])
        self.assertIn("오류", r["flags"])

    def test_name_issue_flag(self):
        r = self.row("2026:회의록.pdf")
        self.assertIn("파일명 주의", r["flags"])

    def test_human_size(self):
        self.assertEqual(human_size(512), "512 B")
        self.assertEqual(human_size(1024 * 1024 * 3), "3.0 MB")


class ScanTest(FixtureCase):
    def test_finds_all_pdfs(self):
        found = find_pdfs(self.root)
        self.assertEqual(len(found), 6)

    def test_exclude_pattern(self):
        found = find_pdfs(self.root, excludes=["*스캔본*"])
        self.assertEqual(len(found), 5)

    def test_summary_counts(self):
        s = self.result["summary"]
        self.assertEqual(s["file_count"], 6)
        self.assertEqual(s["digital"], 3)
        self.assertGreaterEqual(s["scanned"], 1)
        self.assertEqual(s["encrypted"], 1)
        self.assertEqual(s["total_pages"], 3 * 3 + 2 + 1 + 0)  # 전자문서 3부·3쪽 + 스캔 2쪽 + 암호화 1쪽

    def test_duplicates_detected(self):
        dups = self.result["duplicates"]
        self.assertEqual(len(dups), 1)
        self.assertIn("복사본.pdf", dups[0]["paths"])
        self.assertIn("전자문서.pdf", dups[0]["paths"])
        self.assertGreater(dups[0]["wasted_bytes"], 0)

    def test_paths_are_relative(self):
        for r in self.result["files"]:
            self.assertFalse(r["path"].startswith("/"))

    def test_page_histogram_buckets(self):
        labels = [h["label"] for h in self.result["summary"]["page_histogram"]]
        self.assertEqual(labels, ["0", "1~9", "10~49", "50~99", "100~299", "300+"])


class ReportTest(FixtureCase):
    def test_csv_has_bom_and_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(self.result, Path(tmp) / "a.csv")
            raw = path.read_bytes()
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
            with path.open(encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 6)
            self.assertIn("pages", rows[0])

    def test_json_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_json(self.result, Path(tmp) / "a.json")
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["summary"]["file_count"], 6)

    def test_html_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_html(self.result, Path(tmp) / "a.html", csv_name="a.csv")
            html = path.read_text(encoding="utf-8")
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn("<footer", html)
        self.assertIn('<html lang="ko">', html)
        self.assertIn("prefers-reduced-motion", html)
        self.assertIn("모든 종류", html)
        self.assertIn('href="a.csv"', html)

    def test_html_escapes_hostile_names(self):
        evil = {
            "root": "/tmp/<script>alert(1)</script>",
            "files": [
                {
                    "path": "a.pdf",
                    "name": "<img src=x onerror=alert(1)>.pdf",
                    "dir": "<script>",
                    "size_bytes": 1,
                    "size_mb": 0.001,
                    "pages": 1,
                    "kind": "전자문서",
                    "flags": ["<b>x</b>"],
                    "text_chars": 10,
                    "text_per_page": 10.0,
                    "pdf_version": "1.4",
                    "sha256": "0" * 64,
                    "modified": "",
                    "errors": [],
                }
            ],
            "summary": {
                "file_count": 1,
                "total_size_bytes": 1,
                "total_size_human": "1 B",
                "total_pages": 1,
                "kinds": {"전자문서": 1},
                "digital": 1,
                "scanned": 0,
                "encrypted": 0,
                "unknown": 0,
                "ocr_pages": 0,
                "flags": {"<b>x</b>": 1},
                "error_files": [],
                "top_dirs": [],
                "largest": [],
                "page_histogram": [{"label": "1~9", "count": 1}],
            },
            "duplicates": [],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = write_html(evil, Path(tmp) / "evil.html")
            html = path.read_text(encoding="utf-8")
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertNotIn("<img src=x", html.replace("<script id=\"data\" type=\"application/json\">", ""))
        # JSON 블록 안에서도 </ 가 깨져 script 를 닫지 못한다
        self.assertNotIn("</script><script>", html.lower())


class CliTest(FixtureCase):
    def test_scan_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = cli_main(["scan", str(self.root), "--out", tmp, "--name", "t", "--quiet"])
            self.assertIn(code, (0, 1))  # 손상 파일이 있어도 보고서는 만들어진다
            self.assertTrue((Path(tmp) / "t.html").exists())
            self.assertTrue((Path(tmp) / "t.csv").exists())
            self.assertTrue((Path(tmp) / "t.json").exists())

    def test_missing_folder(self):
        self.assertEqual(cli_main(["scan", "/없는/폴더", "--quiet"]), 2)


if __name__ == "__main__":
    unittest.main()
