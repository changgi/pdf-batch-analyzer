"""확장자를 믿지 않는 형식 판별 — 파일 앞부분(매직바이트)만 본다.

`aic`(기록물 무결성 검사기)의 `sniff_magic` 로직을 의존성 없이 옮긴 모듈이다.
표준 라이브러리만 쓰고, 파일을 4KB까지만 읽는다(대용량 폴더에서도 부담이 없다).

왜 필요한가
    이 분석기는 이름이 `.pdf` 인 파일을 모두 PDF 로 열려고 시도한다. 확장자만
    `.pdf` 로 바꿔 둔 PNG·ZIP·HTML 은 "페이지를 읽지 못한 파일"로 조용히
    넘어가고, 그 실패는 나중에 OCR 비용·보존기간 산정에서 티가 난다.
    파일을 열기 전에 이름과 내용이 다른 것을 먼저 골라낸다.

판별 순서
    1. BOM/텍스트 표지(<!DOCTYPE html, <html, <?xml, { , [) — 확장자와 무관하게 텍스트
    2. 시그니처 표(PDF·PNG·JPEG·ZIP·OLE·7z …) — ZIP 은 내부 문자열로 OOXML·HWPX·EPUB 구분
    3. PDF 시그니처가 앞부분 1KB 안에 있으면 PDF (메일 게이트웨이가 앞에 바이트를 붙인 경우)
    4. 아무것도 아니면 None — 판별 불가. 호출자는 기존 경로(확장자 기준)를 그대로 쓴다.
"""

from __future__ import annotations

from pathlib import Path

# (시그니처, 라벨, MIME, 그룹, 확장자들)
MAGIC_SIGNATURES: tuple[tuple[bytes, str, str, str, tuple[str, ...]], ...] = (
    (b"%PDF-", "pdf", "application/pdf", "document", ("pdf",)),
    (b"\x89PNG\r\n\x1a\n", "png", "image/png", "image", ("png",)),
    (b"\xff\xd8\xff", "jpeg", "image/jpeg", "image", ("jpg", "jpeg")),
    (b"GIF87a", "gif", "image/gif", "image", ("gif",)),
    (b"GIF89a", "gif", "image/gif", "image", ("gif",)),
    (b"BM", "bmp", "image/bmp", "image", ("bmp",)),
    (b"II*\x00", "tiff", "image/tiff", "image", ("tif", "tiff")),
    (b"MM\x00*", "tiff", "image/tiff", "image", ("tif", "tiff")),
    (b"RIFF", "riff", "application/octet-stream", "media", ("wav", "avi", "webp")),
    (b"\x1aE\xdf\xa3", "matroska", "video/x-matroska", "media", ("mkv", "webm")),
    (b"OggS", "ogg", "audio/ogg", "media", ("ogg", "opus")),
    (b"ID3", "mp3", "audio/mpeg", "media", ("mp3",)),
    (b"fLaC", "flac", "audio/flac", "media", ("flac",)),
    (b"PK\x03\x04", "zip", "application/zip", "archive",
     ("zip", "docx", "xlsx", "pptx", "hwpx", "odt", "epub")),
    (b"PK\x05\x06", "zip", "application/zip", "archive", ("zip",)),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "ole", "application/x-ole-storage", "document",
     ("doc", "xls", "ppt", "hwp")),
    (b"7z\xbc\xaf\x27\x1c", "7z", "application/x-7z-compressed", "archive", ("7z",)),
    (b"Rar!\x1a\x07", "rar", "application/vnd.rar", "archive", ("rar",)),
    (b"\x1f\x8b", "gzip", "application/gzip", "archive", ("gz", "tgz")),
    (b"\x00\x00\x00", "mp4", "video/mp4", "media", ("mp4", "m4a", "m4v", "mov")),
)

# ZIP 컨테이너 안쪽 이름으로 세부 형식을 가른다.
ZIP_MARKERS: tuple[tuple[bytes, str, str, str], ...] = (
    (b"word/", "docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "document"),
    (b"xl/", "xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "document"),
    (b"ppt/", "pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", "document"),
    (b"version.xml", "hwpx", "application/hwp+zip", "document"),
    (b"mimetypeapplication/epub", "epub", "application/epub+zip", "document"),
)

TEXT_SIGNATURES: tuple[tuple[bytes, str, str, str, tuple[str, ...]], ...] = (
    (b"<!doctype html", "HTML", "text/html", "text", ("html", "htm")),
    (b"<html", "HTML", "text/html", "text", ("html", "htm")),
    (b"<?xml", "XML", "text/xml", "text", ("xml", "svg", "xhtml")),
    (b"{", "JSON", "application/json", "text", ("json",)),
    (b"[", "JSON", "application/json", "text", ("json",)),
)

# 사람이 읽는 이름 — 보고서·화면에 그대로 쓴다.
KOREAN_LABELS: dict[str, str] = {
    "pdf": "PDF",
    "png": "PNG 이미지",
    "jpeg": "JPEG 이미지",
    "gif": "GIF 이미지",
    "bmp": "BMP 이미지",
    "tiff": "TIFF 이미지",
    "rgb": "RGB 이미지",
    "riff": "RIFF 미디어",
    "matroska": "MKV/WebM 영상",
    "ogg": "OGG 오디오",
    "mp3": "MP3 오디오",
    "flac": "FLAC 오디오",
    "mp4": "MP4 영상",
    "zip": "ZIP 압축",
    "ole": "구형 오피스 문서(DOC/XLS/PPT/HWP)",
    "7z": "7Z 압축",
    "rar": "RAR 압축",
    "gzip": "GZIP 압축",
    "docx": "Word 문서",
    "xlsx": "Excel 문서",
    "pptx": "PowerPoint 문서",
    "hwpx": "한글 문서(HWPX)",
    "epub": "EPUB 전자책",
    "HTML": "HTML 웹 페이지",
    "XML": "XML 문서",
    "JSON": "JSON 데이터",
    "txt": "텍스트",
}

HEAD_BYTES = 4096


def korean_label(label: str) -> str:
    return KOREAN_LABELS.get(label, label)


def sniff_bytes(head: bytes) -> dict | None:
    """앞부분 바이트로 형식을 판별한다. 판별 불가면 None.

    반환: {"label", "mime", "group", "extensions", "note"}
    """
    if not head:
        return None

    stripped = head.lstrip(b"\xef\xbb\xbf \t\r\n")
    for token, label, mime, group, exts in TEXT_SIGNATURES:
        if stripped[:16].lower().startswith(token.lower()):
            return {"label": label, "mime": mime, "group": group,
                    "extensions": list(exts), "note": ""}

    for signature, label, mime, group, exts in MAGIC_SIGNATURES:
        if not head.startswith(signature):
            continue
        if label == "zip":
            flat = head.lower().replace(b" ", b"")
            for marker, m_label, m_mime, m_group in ZIP_MARKERS:
                if marker in flat:
                    return {"label": m_label, "mime": m_mime, "group": m_group,
                            "extensions": list(exts) + [m_label],
                            "note": "ZIP 컨테이너 안쪽 구조로 판별"}
        return {"label": label, "mime": mime, "group": group,
                "extensions": list(exts), "note": ""}

    # 메일 게이트웨이·다운로드 도구가 앞에 바이트를 붙인 PDF
    if b"%PDF-" in head[:1024]:
        return {"label": "pdf", "mime": "application/pdf", "group": "document",
                "extensions": ["pdf"], "note": "PDF 시그니처가 파일 첫 바이트가 아님(앞부분 부가 바이트)"}

    return None


def sniff_file(path: Path, head_size: int = HEAD_BYTES) -> dict | None:
    """파일을 head_size 바이트만 읽어 판별한다. 읽기 실패는 None(판별 불가)."""
    try:
        with path.open("rb") as fh:
            head = fh.read(head_size)
    except OSError:
        return None
    return sniff_bytes(head)


def looks_like_pdf(detected: dict | None) -> bool | None:
    """PDF 인가? True/False, 판별 불가면 None."""
    if detected is None:
        return None
    return detected["label"].lower() == "pdf"


def describe_mismatch(declared_name: str, detected: dict) -> str:
    """'이름은 .pdf 이지만 내용은 PNG 이미지입니다' 형태의 한 줄."""
    suffix = Path(declared_name).suffix.lower() or "(확장자 없음)"
    return f"이름은 {suffix} 이지만 내용은 {korean_label(detected['label'])}입니다"
