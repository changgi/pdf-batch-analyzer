#!/usr/bin/env bash
# pdf-batch-analyzer 품질 게이트: 테스트 → 자체 점검 → 보고서 계약 → 비밀키 스캔 → (선택) UI 100점
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== 1. 단위 테스트"
python3 -m unittest discover -s tests -v

echo "== 2. 자체 점검(샘플 PDF 생성 → 분석 → 보고서)"
python3 -m pdfbatch selfcheck

echo "== 3. 예시 보고서 재생성 + HTML 계약"
python3 -m pdfbatch scan samples/demo --out docs --name demo-report --quiet
python3 - <<'PY'
import re
import sys

html = open("docs/demo-report.html", encoding="utf-8").read()
checks = {
    "h1 하나": html.count("<h1") == 1,
    "footer": "<footer" in html,
    "lang=ko": '<html lang="ko">' in html,
    "viewport": 'name="viewport"' in html,
    "reduced-motion": "prefers-reduced-motion" in html,
    "외부 스크립트 없음": not re.search(r"<script[^>]+src=", html),
}
for name, ok in checks.items():
    print(("[PASS] " if ok else "[FAIL] ") + name)
sys.exit(0 if all(checks.values()) else 1)
PY

echo "== 4. 비밀키·개인정보 스캔"
python3 scripts/scan_secrets.py .

if [ -n "${UI_CRAFT:-}" ]; then
  echo "== 5. UI 크래프트 100점 감사 (랜딩 + 예시 보고서)"
  python3 "$UI_CRAFT/tests/verify_ui_craft.py" --file "$PWD/docs/index.html" --strict
  python3 "$UI_CRAFT/tests/verify_ui_craft.py" --file "$PWD/docs/demo-report.html" --strict
else
  echo "== 5. UI 감사 생략 (UI_CRAFT 미지정)"
fi

echo "GATE OK"
