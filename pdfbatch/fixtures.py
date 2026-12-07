"""테스트·데모용 샘플 PDF를 만든다 (reportlab 있으면 사용, 없으면 직접 조립).

네 가지를 만든다.
  전자문서.pdf     — 텍스트 레이어가 있는 정상 PDF(3쪽)
  스캔본.pdf       — 글자가 없는(이미지처럼 만든) PDF(2쪽) → OCR 필요로 분류되어야 한다
  암호화.pdf       — 사용자 암호가 걸린 PDF
  복사본.pdf       — 전자문서.pdf 와 바이트가 같은 중복
  손상.pdf         — PDF 헤더만 있는 깨진 파일
"""

from __future__ import annotations

from pathlib import Path

try:
    from reportlab.pdfgen import canvas

    HAS_REPORTLAB = True
except Exception:  # pragma: no cover
    HAS_REPORTLAB = False


def _simple_pdf(path: Path, pages: int, text: str = "") -> None:
    """reportlab 없이 만드는 최소 PDF(텍스트 한 줄)."""
    objects = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    kids = " ".join(f"{3 + i} 0 R" for i in range(pages))
    objects.append(f"<< /Type /Pages /Kids [{kids}] /Count {pages} >>".encode())
    for _ in range(pages):
        content = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode() if text else b""
        objects.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents "
            + str(len(objects) + 2).encode()
            + b" 0 R /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> >>"
        )
        objects.append(b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n" + content + b"\nendstream")
    body = b"%PDF-1.4\n"
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(body))
        body += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_at = len(body)
    body += f"xref\n0 {len(objects) + 1}\n".encode()
    body += b"0000000000 65535 f \n"
    for off in offsets[1:]:
        body += f"{off:010d} 00000 n \n".encode()
    body += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_at}\n%%EOF\n".encode()
    )
    path.write_bytes(body)


def _text_pdf(path: Path, pages: int, lines: list[str]) -> None:
    c = canvas.Canvas(str(path), pagesize=(595, 842))
    for _ in range(pages):
        y = 780
        for line in lines:
            c.drawString(60, y, line)
            y -= 18
        c.showPage()
    c.save()


def _blank_pdf(path: Path, pages: int) -> None:
    """글자 없는 페이지 — 스캔본 흉내(이미지 대신 빈 페이지)."""
    c = canvas.Canvas(str(path), pagesize=(595, 842))
    for _ in range(pages):
        c.setFillGray(0.92)
        c.rect(40, 40, 515, 762, stroke=0, fill=1)
        c.showPage()
    c.save()


def _encrypted_pdf(path: Path, user_pw: str = "1234") -> None:
    c = canvas.Canvas(str(path), pagesize=(595, 842))
    c.drawString(60, 780, "encrypted sample")
    c.showPage()
    c.save()
    try:
        from pypdf import PdfReader, PdfWriter

        writer = PdfWriter()
        reader = PdfReader(str(path))
        for page in reader.pages:
            writer.add_page(page)
        writer.encrypt(user_pw)
        with path.open("wb") as fh:
            writer.write(fh)
    except Exception:
        pass  # pypdf 가 없으면 암호화 없이 남는다(테스트가 건너뛴다)


def make_fixture_folder(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    lines = [
        "2026년 기록관리 교육 운영 계획",
        "1. 목적 — 공공기관 기록관리 담당자의 실무 역량 강화",
        "2. 대상 — 중앙부처·지방자치단체 기록물관리 전문요원",
        "3. 기간 — 2026. 3. 2. ~ 11. 27.",
    ]
    if HAS_REPORTLAB:
        _text_pdf(root / "전자문서.pdf", 3, lines)
        _blank_pdf(root / "스캔본.pdf", 2)
        _encrypted_pdf(root / "암호화.pdf")
    else:  # pragma: no cover
        _simple_pdf(root / "전자문서.pdf", 3, "text layer sample")
        _simple_pdf(root / "스캔본.pdf", 2, "")
        _simple_pdf(root / "암호화.pdf", 1, "not really encrypted")
    (root / "복사본.pdf").write_bytes((root / "전자문서.pdf").read_bytes())
    (root / "손상.pdf").write_bytes(b"%PDF-1.7\nthis is not a real pdf\n%%EOF\n")
    (root / "2026:회의록.pdf").write_bytes((root / "전자문서.pdf").read_bytes() + b"\n% variant\n")
    return root
