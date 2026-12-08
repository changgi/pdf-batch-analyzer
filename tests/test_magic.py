#!/usr/bin/env python3
"""매직바이트 형식 판별 회귀 테스트.

    python3 -m pytest -q tests/test_magic.py

핵심은 두 가지다.
  1) 이름만 .pdf 인 PNG·HTML·ZIP(docx) 이 "형식 위장"으로 잡히고 PDF 로 열리지 않는다.
  2) 브라우저(docs/magic-sniff.js)와 파이썬(pdfbatch/magic.py)이 같은 답을 낸다.
"""

from __future__ import annotations

import base64
import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pdfbatch.analyze import analyze_file  # noqa: E402
from pdfbatch.magic import (korean_label, looks_like_pdf, sniff_bytes,  # noqa: E402
                            sniff_file)
from pdfbatch.report import write_csv, write_html  # noqa: E402
from pdfbatch.scan import scan  # noqa: E402

PNG_HEAD = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
HTML_HEAD = b"<!doctype html><html><body>\xed\x91\x9c\xec\xa7\x80</body></html>"
DOCX_HEAD = b"PK\x03\x04\x14\x00\x00\x00" + b"word/document.xml"
HWPX_HEAD = b"PK\x03\x04\x14\x00\x00\x00" + b"mimetypeapplication/hwp+zip"
PDF_HEAD = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"

SAMPLES = {
    "표지_스캔.pdf": PNG_HEAD,
    "안내문.pdf": HTML_HEAD,
    "붙임_서식.pdf": DOCX_HEAD,
    "한글붙임.pdf": HWPX_HEAD,
    "요약본.pdf": PDF_HEAD,
    "무엇인가.pdf": b"\x00\x01\x02\x03not a known format",
}


class SniffBytesTest(unittest.TestCase):
    def test_signature_labels(self):
        self.assertEqual(sniff_bytes(PNG_HEAD)["label"], "png")
        self.assertEqual(sniff_bytes(HTML_HEAD)["label"], "HTML")
        self.assertEqual(sniff_bytes(DOCX_HEAD)["label"], "docx")
        self.assertEqual(sniff_bytes(THREE := b"PK\x03\x04" + b"xl/workbook.xml")["label"], "xlsx")
        self.assertEqual(sniff_bytes(THREE)["group"], "document")
        self.assertEqual(sniff_bytes(PDF_HEAD)["label"], "pdf")
        self.assertIsNone(sniff_bytes(b"\x00\x01\x02\x03not a known format"))
        self.assertIsNone(sniff_bytes(b""))

    def test_leading_bytes_pdf_is_pdf(self):
        detected = sniff_bytes(b"\r\n\r\n     " + PDF_HEAD)
        self.assertTrue(looks_like_pdf(detected))

    def test_korean_label(self):
        self.assertEqual(korean_label("png"), "PNG 이미지")
        self.assertEqual(korean_label("docx"), "Word 문서")
        self.assertEqual(korean_label("없는라벨"), "없는라벨")


class DisguiseAnalysisTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "기록물"
        self.root.mkdir(parents=True)
        for name, head in SAMPLES.items():
            (self.root / name).write_bytes(head)

    def tearDown(self):
        self.tmp.cleanup()

    def test_disguised_png_is_flagged_not_opened(self):
        row = analyze_file(self.root / "표지_스캔.pdf")
        self.assertEqual(row["kind"], "형식 위장")
        self.assertIs(row["format_match"], False)
        self.assertEqual(row["detected_format"], "PNG 이미지")
        self.assertIn("형식 위장", row["flags"])
        self.assertIn("PNG 이미지", row["format_note"])
        self.assertEqual(row["pages"], 0)
        self.assertTrue(any("PNG 이미지" in e for e in row["errors"]))

    def test_disguised_html_and_zip(self):
        html_row = analyze_file(self.root / "안내문.pdf")
        docx_row = analyze_file(self.root / "붙임_서식.pdf")
        self.assertEqual(html_row["detected_format"], "HTML 웹 페이지")
        self.assertEqual(docx_row["detected_format"], "Word 문서")
        for row in (html_row, docx_row):
            self.assertEqual(row["kind"], "형식 위장")
            self.assertIn("형식 위장", row["flags"])

    def test_real_pdf_matches(self):
        row = analyze_file(self.root / "요약본.pdf")
        self.assertIs(row["format_match"], True)
        self.assertEqual(row["detected_format"], "PDF")
        self.assertNotIn("형식 위장", row["flags"])

    def test_unknown_head_is_not_accused(self):
        row = analyze_file(self.root / "무엇인가.pdf")
        self.assertIsNone(row["format_match"])
        self.assertNotIn("형식 위장", row["flags"])

    def test_scan_summary_and_reports(self):
        result = scan(self.root, workers=1)
        s = result["summary"]
        self.assertEqual(s["file_count"], 6)
        self.assertEqual(s["disguised"], 4)
        self.assertEqual(len(s["misnamed"]), 4)
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = write_csv(result, Path(tmp) / "a.csv")
            with csv_path.open(encoding="utf-8-sig", newline="") as fh:
                rows = list(csv.DictReader(fh))
            self.assertIn("detected_format", rows[0])
            self.assertIn("format_note", rows[0])
            fake = next(r for r in rows if r["name"] == "표지_스캔.pdf")
            self.assertEqual(fake["detected_format"], "PNG 이미지")
            self.assertEqual(fake["format_match"], "False")

            html_path = write_html(result, Path(tmp) / "a.html", csv_name="a.csv")
            html = html_path.read_text(encoding="utf-8")
        self.assertIn("형식 위장", html)
        self.assertIn("PNG 이미지", html)


@unittest.skipUnless(shutil.which("node") or Path("/workspace/.node/node-v22.23.5-linux-x64/bin/node").exists(),
                     "Node.js 없음 — 브라우저 규칙 대조 생략")
class BrowserParityTest(unittest.TestCase):
    NODE_SNIPPET = r"""
const M = require(process.argv[1]);
const items = JSON.parse(process.argv[2]);
const out = {};
for (const it of items) {
  const bytes = new Uint8Array(Buffer.from(it.b64, "base64"));
  const d = M.sniffBytes(bytes);
  out[it.name] = d ? {label: d.label, name: d.name, note: d.note} : null;
}
process.stdout.write(JSON.stringify(out));
"""

    def node(self):
        return shutil.which("node") or "/workspace/.node/node-v22.23.5-linux-x64/bin/node"

    def test_browser_and_python_agree(self):
        import subprocess

        payload = [{"name": k, "b64": base64.b64encode(v).decode()} for k, v in SAMPLES.items()]
        proc = subprocess.run([self.node(), "-e", self.NODE_SNIPPET,
                               str(ROOT / "docs" / "magic-sniff.js"), json.dumps(payload)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:400])
        js = json.loads(proc.stdout)
        for name, head in SAMPLES.items():
            py = sniff_bytes(head)
            if py is None:
                self.assertIsNone(js[name], name)
                continue
            self.assertEqual(js[name]["label"], py["label"], name)
            self.assertEqual(js[name]["name"], korean_label(py["label"]), name)

    def test_browser_file_heads(self):
        """실제 샘플 PDF도 브라우저 규칙이 PDF 로 본다."""
        import subprocess

        sample = ROOT / "samples" / "demo" / "요약본.pdf"
        head = sample.read_bytes()[:4096]
        payload = [{"name": "요약본.pdf", "b64": base64.b64encode(head).decode()}]
        proc = subprocess.run([self.node(), "-e", self.NODE_SNIPPET,
                               str(ROOT / "docs" / "magic-sniff.js"), json.dumps(payload)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[:400])
        self.assertEqual(json.loads(proc.stdout)["요약본.pdf"]["label"], "pdf")
        self.assertEqual(sniff_file(sample)["label"], "pdf")


if __name__ == "__main__":
    unittest.main()
