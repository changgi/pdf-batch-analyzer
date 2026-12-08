"""명령줄 진입점.

    python -m pdfbatch scan ./문서 --out ./_analysis
    python -m pdfbatch scan ./문서 --no-text --workers 1 --exclude '*/개인/*'
    python -m pdfbatch selfcheck
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

from .analyze import HAS_PYPDF, human_size
from .report import write_csv, write_html, write_json
from .scan import scan


def cmd_scan(args: argparse.Namespace) -> int:
    root = Path(args.folder).expanduser().resolve()
    if not root.exists():
        print(f"폴더가 없습니다: {root}", file=sys.stderr)
        return 2
    out = Path(args.out).expanduser().resolve() if args.out else root / "_analysis"
    out.mkdir(parents=True, exist_ok=True)

    total = {"n": 0}

    def progress(done: int, all_files: int) -> None:
        if not args.quiet and (done == all_files or done % 25 == 0):
            print(f"\r분석 {done}/{all_files}", end="", flush=True)

    result = scan(root, excludes=args.exclude, workers=args.workers, with_text=not args.no_text, progress=progress)
    # 보고서에 남는 폴더 이름은 현재 위치 기준 상대 경로로 — 배포된 예시 보고서에 내부 절대 경로가 새지 않게
    try:
        rel = Path(os.path.relpath(root, Path.cwd()))
        if not str(rel).startswith(".."):
            result["root"] = str(rel)
    except (ValueError, OSError):
        pass
    if not args.quiet:
        print()

    s = result["summary"]
    stem = args.name or "pdf-report"
    csv_path = write_csv(result, out / f"{stem}.csv")
    html_path = write_html(result, out / f"{stem}.html", csv_name=csv_path.name)
    json_path = write_json(result, out / f"{stem}.json")

    print(f"파일 {s['file_count']}개 · 총 {s['total_pages']:,}쪽 · {s['total_size_human']}")
    print(f"  전자문서 {s['digital']} · 스캔(OCR 필요) {s['scanned']} ( {s['ocr_pages']:,}쪽 ) · 암호화 {s['encrypted']} · 미확인 {s['unknown']}")
    if s.get("disguised"):
        print(f"  ⚠ 이름과 내용이 다른 파일 {s['disguised']}개 — 확장자만 .pdf 인 다른 형식입니다(보고서 '주의 표시' 참고)")
        for path in s.get("misnamed", [])[:5]:
            print(f"     · {path}")
    if result["duplicates"]:
        print(f"  중복 묶음 {len(result['duplicates'])}개 · 낭비 {human_size(sum(g['wasted_bytes'] for g in result['duplicates']))}")
    if s["error_files"]:
        print(f"  읽지 못한 파일 {len(s['error_files'])}개 — 보고서의 '읽지 못한 파일' 참고")
    print(f"보고서: {html_path}")
    print(f"        {csv_path.name} · {json_path.name}")
    if not HAS_PYPDF:
        print("참고: pypdf 가 없어 바이트 기반 간이 모드로 분석했습니다 (pip install pypdf 권장).")
    return 0 if not s["error_files"] else 1


def cmd_selfcheck(args: argparse.Namespace) -> int:
    """샘플 PDF를 만들어 전체 파이프라인을 한 번 돌린다(설치 확인용)."""
    from .fixtures import make_fixture_folder

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "샘플"
        make_fixture_folder(root)
        result = scan(root, workers=2)
        s = result["summary"]
        ok = s["file_count"] >= 4 and s["digital"] >= 1 and s["scanned"] >= 1 and s["encrypted"] >= 1
        write_html(result, Path(tmp) / "report.html")
        print(
            f"파일 {s['file_count']}개 · 전자문서 {s['digital']} · 스캔 {s['scanned']} · 암호화 {s['encrypted']} "
            f"· 중복 {len(result['duplicates'])} → {'OK' if ok else 'FAIL'}"
        )
        return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="pdfbatch", description="PDF 일괄 분석 — 페이지·종류·OCR 필요·중복을 한 번에")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sc = sub.add_parser("scan", help="폴더를 훑어 보고서를 만든다")
    sc.add_argument("folder", help="PDF가 들어 있는 폴더")
    sc.add_argument("--out", help="보고서를 저장할 폴더 (기본: <폴더>/_analysis)")
    sc.add_argument("--name", help="보고서 파일 이름(확장자 제외)")
    sc.add_argument("--workers", type=int, default=4, help="동시에 읽을 파일 수 (기본 4)")
    sc.add_argument("--no-text", action="store_true", help="텍스트 추출을 건너뛴다(빠름)")
    sc.add_argument("--exclude", action="append", default=[], help="제외 패턴(여러 번 쓸 수 있음, 예: '*/개인/*')")
    sc.add_argument("--quiet", action="store_true")
    sc.set_defaults(func=cmd_scan)

    self_ = sub.add_parser("selfcheck", help="샘플 PDF로 스스로 점검")
    self_.set_defaults(func=cmd_selfcheck)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
