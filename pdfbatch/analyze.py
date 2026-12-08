"""PDF 한 파일을 분석해 사전(dict) 하나로 돌려준다.

pypdf 가 있으면 페이지·암호화·텍스트를 정확히 읽고, 없으면 원본 바이트만으로
헤더 버전·암호화 표시·페이지 객체 수를 추정한다(무의존 모드). 어느 모드든
읽기 실패는 예외로 터뜨리지 않고 `errors` 목록에 남긴다.

분석 결과의 필드는 `report.py`와 CSV 헤더가 함께 쓴다. 필드를 바꾸면 세 곳을 같이 고친다.
"""

from __future__ import annotations

import hashlib
import os
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from .magic import describe_mismatch, korean_label, looks_like_pdf, sniff_file

PDF_HEADER = re.compile(rb"%PDF-(\d\.\d)")
PAGE_OBJ = re.compile(rb"/Type\s*/Page[^s]")
OBJECT_STREAM = re.compile(rb"/ObjStm")

try:  # 선택 의존성
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError

    HAS_PYPDF = True
except Exception:  # pragma: no cover - 환경에 따라
    PdfReader = None
    PdfReadError = Exception
    HAS_PYPDF = False


SCANNED_TEXT_PER_PAGE = 40  # 쪽당 글자가 이보다 적으면 스캔본(OCR 필요)으로 본다
LARGE_FILE_BYTES = 50 * 1024 * 1024
NAME_ISSUES = re.compile(r"[\\/:*?\"<>|]|^\s|\s$")


def sha256_of(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def _read_fallback(path: Path) -> dict:
    """pypdf 없이(또는 실패했을 때) 바이트만으로 아는 것."""
    raw = path.read_bytes()
    header = PDF_HEADER.search(raw[:1024])
    pages = len(PAGE_OBJ.findall(raw))
    if pages == 0 and OBJECT_STREAM.search(raw):
        pages = 0  # 객체 스트림은 세지 못한다 — 모른다고 표시한다
    return {
        "pdf_version": header.group(1).decode() if header else "",
        "pages": pages,
        "encrypted": b"/Encrypt" in raw,
        "text_chars": None,
        "reader": "bytes",
    }


def analyze_file(path: Path, with_text: bool = True) -> dict:
    stat = path.stat()
    row = {
        "path": str(path),
        "name": path.name,
        "dir": str(path.parent),
        "size_bytes": stat.st_size,
        "size_mb": round(stat.st_size / (1024 * 1024), 3),
        "modified": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).astimezone().isoformat(timespec="seconds"),
        "sha256": "",
        "pdf_version": "",
        "pages": 0,
        "encrypted": False,
        "text_chars": None,
        "text_per_page": None,
        "kind": "미확인",
        "reader": "none",
        "detected_format": "",      # 매직바이트로 본 실제 형식(사람이 읽는 이름)
        "format_match": None,        # True=이름과 내용 일치, False=위장, None=판별 불가
        "format_note": "",
        "errors": [],
        "flags": [],
    }

    try:
        row["sha256"] = sha256_of(path)
    except OSError as exc:
        row["errors"].append(f"읽기 실패: {exc}")
        row["kind"] = "읽기 실패"
        return row

    # ── 이름과 내용이 다른 파일을 먼저 골라낸다(파일을 열기 전에) ──
    detected = sniff_file(path)
    row["format_match"] = looks_like_pdf(detected)
    if detected:
        row["detected_format"] = korean_label(detected["label"])
        if detected.get("note"):
            row["format_note"] = detected["note"]
    if row["format_match"] is False:
        row["format_note"] = describe_mismatch(path.name, detected)
        row["kind"] = "형식 위장"
        row["errors"].append(row["format_note"] + " — PDF 로 열지 않았습니다")
        row["flags"] = classify(row)
        return row

    raw_info = None
    if HAS_PYPDF:
        try:
            reader = PdfReader(str(path))
            row["reader"] = "pypdf"
            row["encrypted"] = bool(reader.is_encrypted)
            meta = reader.metadata
            if meta and getattr(meta, "pdf_header", None):
                row["pdf_version"] = str(meta.pdf_header).replace("%PDF-", "")
            if row["encrypted"]:
                try:  # 암호가 없으면 페이지를 열 수 없다 — 암호화 사실만 기록하고 넘어간다
                    row["pages"] = len(reader.pages)
                except Exception:
                    row["pages"] = 0
            else:
                row["pages"] = len(reader.pages)
                if with_text:
                    chars = 0
                    for page in reader.pages:
                        try:
                            chars += len(page.extract_text() or "")
                        except Exception:
                            row["errors"].append("일부 페이지 텍스트 추출 실패")
                            break
                    row["text_chars"] = chars
        except (PdfReadError, Exception) as exc:  # 손상 파일·암호 오류 등
            if not row["encrypted"]:
                row["errors"].append(f"pypdf: {type(exc).__name__}: {exc}"[:200])
            raw_info = _read_fallback(path)
    else:
        raw_info = _read_fallback(path)

    if not row["pdf_version"]:
        row["pdf_version"] = _read_fallback(path)["pdf_version"] if raw_info is None else raw_info["pdf_version"]

    if raw_info:
        row["reader"] = "bytes"
        row["pdf_version"] = row["pdf_version"] or raw_info["pdf_version"]
        row["pages"] = row["pages"] or raw_info["pages"]
        row["encrypted"] = row["encrypted"] or raw_info["encrypted"]

    pages = row["pages"] or 0
    if row["text_chars"] is not None and pages:
        row["text_per_page"] = round(row["text_chars"] / pages, 1)
    if pages == 0:
        row["kind"] = "페이지 미확인"
    elif row["encrypted"]:
        row["kind"] = "암호화"
    elif row["text_chars"] is None:
        row["kind"] = "본문 미확인"
    elif row["text_per_page"] >= SCANNED_TEXT_PER_PAGE:
        row["kind"] = "전자문서"
    else:
        row["kind"] = "스캔(OCR 필요)"

    row["flags"] = classify(row)
    return row


def classify(row: dict) -> list[str]:
    flags = []
    if row.get("format_match") is False:
        # 위장 파일은 열지 않았으니 '페이지 없음'·'오류'를 덧붙이지 않는다.
        flags.append("형식 위장")
        if row["size_bytes"] >= LARGE_FILE_BYTES:
            flags.append("대용량")
        if NAME_ISSUES.search(row["name"]):
            flags.append("파일명 주의")
        if row["name"] != unicodedata.normalize("NFC", row["name"]):
            flags.append("파일명 NFD")
        return flags
    if row["errors"]:
        flags.append("오류")
    if row["encrypted"]:
        flags.append("암호화")
    if row["pages"] == 0:
        flags.append("페이지 없음")
    if row["kind"] == "스캔(OCR 필요)":
        flags.append("OCR 필요")
    if row["size_bytes"] >= LARGE_FILE_BYTES:
        flags.append("대용량")
    name = row["name"]
    if NAME_ISSUES.search(name):
        flags.append("파일명 주의")
  # macOS 에서 만든 한글 파일명이 NFD 로 저장된 경우(검색·정렬이 어긋난다)
    if name != unicodedata.normalize("NFC", name):
        flags.append("파일명 NFD")
    if name.lower().endswith(".pdf") and name != name.lower() and name.endswith(".PDF"):
        flags.append("확장자 대문자")
    return flags


def human_size(num: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if num < 1024 or unit == "GB":
            return f"{num:.0f} {unit}" if unit != "MB" else f"{num:.1f} {unit}"
        num /= 1024
    return f"{num:.1f} GB"
