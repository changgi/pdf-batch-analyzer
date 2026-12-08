"""폴더 단위 스캔 — 여러 PDF를 병렬로 분석하고 묶음·통계를 만든다."""

from __future__ import annotations

import fnmatch
import os
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .analyze import analyze_file, human_size


def find_pdfs(root: Path, excludes: list[str] | None = None) -> list[Path]:
    excludes = excludes or []
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for name in filenames:
            if not name.lower().endswith(".pdf"):
                continue
            path = Path(dirpath) / name
            rel = str(path.relative_to(root))
            if any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(name, pat) for pat in excludes):
                continue
            found.append(path)
    return sorted(found)


def scan(
    root: Path,
    excludes: list[str] | None = None,
    workers: int = 4,
    with_text: bool = True,
    progress=None,
) -> dict:
    files = find_pdfs(root, excludes)
    rows: list[dict] = []

    if workers <= 1 or len(files) <= 2:
        for i, path in enumerate(files):
            rows.append(analyze_file(path, with_text=with_text))
            if progress:
                progress(i + 1, len(files))
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(analyze_file, path, with_text) for path in files]
            for i, fut in enumerate(futures):
                rows.append(fut.result())
                if progress:
                    progress(i + 1, len(files))

    for row in rows:  # 폴더 표기를 루트 기준 상대경로로 바꾼다
        try:
            row["dir"] = str(Path(row["dir"]).relative_to(root)) or "."
        except ValueError:
            pass
        try:
            row["path"] = str(Path(row["path"]).relative_to(root))
        except ValueError:
            pass

    summary = summarize(rows)
    return {"root": str(root), "files": rows, "summary": summary, "duplicates": duplicate_groups(rows)}


def duplicate_groups(rows: list[dict]) -> list[dict]:
    by_hash = defaultdict(list)
    for row in rows:
        if row["sha256"]:
            by_hash[row["sha256"]].append(row["path"])
    groups = [{"sha250": h[:12], "sha256": h, "paths": paths, "wasted_bytes": 0} for h, paths in by_hash.items() if len(paths) > 1]
    by_path_size = {row["path"]: row["size_bytes"] for row in rows}
    for g in groups:
        g["wasted_bytes"] = by_path_size.get(g["paths"][0], 0) * (len(g["paths"]) - 1)
        g["wasted_human"] = human_size(g["wasted_bytes"])
    return sorted(groups, key=lambda g: -g["wasted_bytes"])


def summarize(rows: list[dict]) -> dict:
    kinds = Counter(row["kind"] for row in rows)
    flags = Counter(flag for row in rows for flag in row["flags"])
    pages = sum(row["pages"] for row in rows if row["pages"])
    size = sum(row["size_bytes"] for row in rows)
    errors = [row["path"] for row in rows if row["errors"]]
    ocr_pages = sum(row["pages"] for row in rows if row["kind"] == "스캔(OCR 필요)")
    dirs = Counter(row["dir"] for row in rows)
    return {
        "file_count": len(rows),
        "total_size_bytes": size,
        "total_size_human": human_size(size),
        "total_pages": pages,
        "kinds": dict(kinds),
        "digital": kinds.get("전자문서", 0),
        "scanned": kinds.get("스캔(OCR 필요)", 0),
        "encrypted": kinds.get("암호화", 0),
        "disguised": kinds.get("형식 위장", 0),
        "misnamed": [row["path"] for row in rows if row.get("format_match") is False],
        "unknown": len(rows) - kinds.get("전자문서", 0) - kinds.get("스캔(OCR 필요)", 0)
        - kinds.get("암호화", 0) - kinds.get("형식 위장", 0),
        "ocr_pages": ocr_pages,
        "flags": dict(flags),
        "error_files": errors,
        "top_dirs": dirs.most_common(8),
        "largest": sorted(rows, key=lambda r: -r["size_bytes"])[:5],
        "page_histogram": histogram([row["pages"] for row in rows]),
    }


def histogram(pages: list[int]) -> list[dict]:
    """페이지 수 분포 — 보고서 막대 그래프용."""
    buckets = [
        ("0", lambda n: n == 0),
        ("1~9", lambda n: 1 <= n <= 9),
        ("10~49", lambda n: 10 <= n <= 49),
        ("50~99", lambda n: 50 <= n <= 99),
        ("100~299", lambda n: 100 <= n <= 299),
        ("300+", lambda n: n >= 300),
    ]
    out = []
    for label, test in buckets:
        out.append({"label": label, "count": sum(1 for n in pages if test(n))})
    return out
