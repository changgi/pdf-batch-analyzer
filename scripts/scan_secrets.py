#!/usr/bin/env python3
"""저장소에 섞여 들어간 비밀키·토큰·개인정보를 찾아 마스킹해 보고한다.

    python3 scripts/scan_secrets.py [path]

종료코드: 0 = 발견 없음, 1 = 발견(빌드 실패로 이어짐)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".vercel", "shots"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".pdf", ".zip"}

PATTERNS = [
    ("서울시 인증키(경로형)", re.compile(r"swopenapi\.seoul\.go\.kr/api/subway/([0-9a-zA-Z]{20,})"), 1),
    ("일반 API 키", re.compile(r"\b(?:sk|pk|rk|ghp|gho|glpat|xox[baprs])[-_][A-Za-z0-9_\-]{16,}"), 0),
    ("AWS 키", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), 0),
    ("Bearer 토큰", re.compile(r"Bearer\s+([A-Za-z0-9._\-]{20,})"), 1),
    ("개인 휴대전화", re.compile(r"\b01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}\b"), 0),
    ("주민등록번호 형태", re.compile(r"\b\d{6}[-]\d{7}\b"), 0),
    ("이메일", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b"), 0),
]

ALLOW_EMAIL = {"noreply@github.com", "warpies@gmail.com"}  # 고지·소유자 표기는 허용


def mask(token: str) -> str:
    if len(token) <= 8:
        return token[:2] + "*" * max(0, len(token) - 2)
    return token[:4] + "*" * (len(token) - 8) + token[-4:]


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    findings = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in SKIP_EXT:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for name, pattern, group in PATTERNS:
                for m in pattern.finditer(line):
                    value = m.group(group)
                    if name == "이메일" and value in ALLOW_EMAIL:
                        continue
                    findings.append((str(path.relative_to(root)), lineno, name, mask(value)))

    if not findings:
        print("발견 없음")
        return 0
    for rel, lineno, name, masked in findings:
        print(f"{rel}:{lineno}  {name}  {masked}")
    print(f"총 {len(findings)}건 — 위 값을 지우거나 환경변수로 옮기세요.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
