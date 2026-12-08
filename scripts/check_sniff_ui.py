#!/usr/bin/env python3
"""로컬 서버로 docs/index.html 을 열어 확장자 위장 검사 UI 를 실제로 눌러 본다.

    python3 scripts/check_sniff_ui.py      (내부에서 http.server 8321 을 띄운다)

검사
  1) 예시 버튼 → 파일 3건이 모두 "형식 위장"으로 표시되는가
  2) 콘솔 오류 0
  3) 390px 가로 넘침 0
"""
from __future__ import annotations

import http.server
import json
import socketserver
import sys
import threading
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 8337


def serve():
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT / "docs"))
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    httpd.allow_reuse_address = True
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def main() -> int:
    from playwright.sync_api import sync_playwright

    httpd = serve()
    errors: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="networkidle")
            page.click("#sampleBtn")
            page.wait_for_timeout(600)
            verdicts = page.eval_on_selector_all(".sniff-list .verdict", "els => els.map(e => e.textContent.trim())")
            summary = page.inner_text("#sniffSum")
            details = page.eval_on_selector_all(".sniff-list .sniff-name small", "els => els.map(e => e.textContent.trim())")

            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(400)
            overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            browser.close()
    finally:
        httpd.shutdown()

    ok = True
    print(f"[{'PASS' if verdicts.count('형식 위장') == 3 else 'FAIL'}] 예시 3건 위장 판정: {verdicts}")
    print(f"[{'PASS' if '형식 위장 3건' in summary else 'FAIL'}] 요약 문구: {summary}")
    print(f"[{'PASS' if not errors else 'FAIL'}] 콘솔 오류 {len(errors)}건")
    for e in errors[:3]:
        print("   ", e)
    print(f"[{'PASS' if abs(overflow) < 1 else 'FAIL'}] 390px 가로 넘침 {overflow}px")
    for d in details:
        print("    ·", d)
    if verdicts.count("형식 위장") != 3 or "형식 위장 3건" not in summary or errors or abs(overflow) >= 1:
        ok = False
    print("RESULT", "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
