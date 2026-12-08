"""분석 결과를 CSV·JSON·HTML 보고서로 쓴다.

HTML 은 파일 하나로 끝나는 자체 포함 문서다(외부 스크립트·폰트 없음).
파일 이름은 전부 HTML 이스케이프하고, JSON 은 `</`를 깨뜨려 script 태그를 막는다.
"""

from __future__ import annotations

import csv
import html
import json
from datetime import datetime
from pathlib import Path

CSV_COLUMNS = [
    "path",
    "name",
    "dir",
    "size_bytes",
    "size_mb",
    "pages",
    "kind",
    "encrypted",
    "text_chars",
    "text_per_page",
    "pdf_version",
    "detected_format",
    "format_match",
    "format_note",
    "sha256",
    "modified",
    "flags",
    "errors",
]


def write_csv(result: dict, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for row in result["files"]:
            flat = dict(row)
            flat["flags"] = " | ".join(row["flags"])
            flat["errors"] = " | ".join(row["errors"])
            writer.writerow(flat)
    return path


def write_json(result: dict, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def write_html(result: dict, path: Path, csv_name: str = "") -> Path:
    s = result["summary"]
    rows = result["files"]
    generated = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    data_json = json.dumps(
        {
            "files": [
                {
                    "path": r["path"],
                    "name": r["name"],
                    "dir": r["dir"],
                    "size": r["size_mb"],
                    "pages": r["pages"],
                    "kind": r["kind"],
                    "flags": r["flags"],
                    "text": r["text_per_page"],
                    "format": r.get("detected_format", ""),
                    "note": r.get("format_note", ""),
                    "errors": r["errors"],
                }
                for r in rows
            ],
            "duplicates": result["duplicates"],
        },
        ensure_ascii=False,
    ).replace("<", "\\u003c").replace(">", "\\u003e")

    def fmt(n):
        return f"{n:,}"

    kinds = s["kinds"]
    kind_total = max(1, s["file_count"])
    kind_rows = "\n".join(
        f"""<li><span class="kind__label">{html.escape(k)}</span>
          <span class="kind__bar"><span style="width:{(v / kind_total) * 100:.1f}%"></span></span>
          <b>{fmt(v)}</b><span class="kind__pct">{v / kind_total * 100:.0f}%</span></li>"""
        for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])
    )

    hist_max = max([h["count"] for h in s["page_histogram"]] + [1])
    hist_rows = "\n".join(
        f"""<li><span class="hist__label">{html.escape(h["label"])}</span>
          <span class="hist__col"><span style="height:{(h["count"] / hist_max) * 100:.1f}%"></span></span>
          <b>{fmt(h["count"])}</b></li>"""
        for h in s["page_histogram"]
    )

    flag_rows = "\n".join(
        f'<span class="tag">{html.escape(k)} <b>{fmt(v)}</b></span>' for k, v in sorted(s["flags"].items(), key=lambda kv: -kv[1])
    ) or '<span class="tag">특이사항 없음</span>'

    dup_html = (
        "\n".join(
            f"""<li><code>{html.escape(g["sha250"])}</code>
              <span>{len(g["paths"])}부 · 낭비 {html.escape(g["wasted_human"])}</span>
              <ul>{''.join(f'<li>{html.escape(p)}</li>' for p in g["paths"])}</ul></li>"""
            for g in result["duplicates"]
        )
        or "<li>같은 내용의 PDF가 없습니다.</li>"
    )

    err_html = (
        "\n".join(f'<li><b>{html.escape(r["name"])}</b> — {html.escape("; ".join(r["errors"]))}</li>' for r in rows if r["errors"])
        or "<li>읽지 못한 파일이 없습니다.</li>"
    )

    csv_link = (
        f'<a class="btn" href="{html.escape(csv_name)}" download>CSV 내려받기</a>' if csv_name else ""
    )

    template = TEMPLATE
    out = (
        template.replace("{{TITLE_DIR}}", html.escape(Path(result["root"]).name or result["root"]))
        .replace("{{ROOT}}", html.escape(result["root"]))
        .replace("{{GENERATED}}", generated)
        .replace("{{FILES}}", fmt(s["file_count"]))
        .replace("{{PAGES}}", fmt(s["total_pages"]))
        .replace("{{SIZE}}", html.escape(s["total_size_human"]))
        .replace("{{SCANNED}}", fmt(s["scanned"]))
        .replace("{{SCANNED_PAGES}}", fmt(s["ocr_pages"]))
        .replace("{{DIGITAL}}", fmt(s["digital"]))
        .replace("{{ENCRYPTED}}", fmt(s["encrypted"]))
        .replace("{{UNKNOWN}}", fmt(s["unknown"]))
        .replace("{{DUPS}}", fmt(len(result["duplicates"])))
        .replace("{{DISGUISED}}", fmt(s.get("disguised", 0)))
        .replace("{{KIND_ROWS}}", kind_rows)
        .replace("{{HIST_ROWS}}", hist_rows)
        .replace("{{FLAG_TAGS}}", flag_rows)
        .replace("{{DUP_LIST}}", dup_html)
        .replace("{{ERR_LIST}}", err_html)
        .replace("{{CSV_LINK}}", csv_link)
        .replace("{{DATA_JSON}}", data_json)
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(out, encoding="utf-8")
    return path


TEMPLATE = """<!doctype html>
<html lang="ko">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="theme-color" content="#101828" />
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23101828'/%3E%3Cpath d='M10 8h8l4 4v12H10z' fill='none' stroke='%237fd3dd' stroke-width='2'/%3E%3Cpath d='M18 8v4h4' fill='none' stroke='%237fd3dd' stroke-width='2'/%3E%3C/svg%3E" />
    <title>PDF 일괄 분석 결과 — {{TITLE_DIR}}</title>
    <meta name="description" content="PDF 폴더 {{FILES}}개 파일의 페이지·종류·OCR 필요 여부·중복을 정리한 분석 보고서입니다." />
    <style>
      :root {
        --ink: #101828;
        --ink-2: #344054;
        --muted: #667085;
        --line: #e4e7ec;
        --paper: #f6f7f9;
        --surface: #ffffff;
        --accent: #0f5c6b;
        --accent-soft: #e6f2f3;
        --warn: #a4541a;
        --font: "Pretendard", -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Malgun Gothic", "Segoe UI", "Noto Sans KR", sans-serif;
        --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      }
      *, *::before, *::after { box-sizing: border-box; }
      html, body { overflow-x: clip; }
      body {
        margin: 0; background: var(--paper); color: var(--ink);
        font-family: var(--font); font-size: 15px; line-height: 1.6; letter-spacing: -0.01em;
        word-break: keep-all; overflow-wrap: break-word;
      }
      a { color: var(--accent); }
      :focus-visible { outline: 3px solid #1f6feb; outline-offset: 2px; border-radius: 4px; }
      button, input, select { font: inherit; color: inherit; touch-action: manipulation; }
      .wrap { max-width: 1180px; margin-inline: auto; padding-inline: 24px; }
      header { background: var(--surface); border-bottom: 1px solid var(--line); }
      .head { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; padding: 28px 0 22px; flex-wrap: wrap; }
      .eyebrow { margin: 0 0 6px; color: var(--accent); font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase; }
      h1 { margin: 0; font-size: clamp(22px, 3vw, 30px); letter-spacing: -0.03em; line-height: 1.25; }
      h1 span { display: block; margin-top: 6px; color: var(--muted); font-size: 14px; font-weight: 500; letter-spacing: 0; }
      .btn { display: inline-flex; align-items: center; min-height: 44px; padding: 0 16px; border-radius: 8px; background: var(--ink); color: #fff; font-size: 14px; font-weight: 700; text-decoration: none; }
      .btn:hover { background: #1d2939; }
      main { padding: 26px 0 40px; }
      .kpi { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 1px; background: var(--line); border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
      .kpi div { background: var(--surface); padding: 16px 18px; }
      .kpi dt { color: var(--muted); font-size: 12px; font-weight: 700; letter-spacing: 0.03em; }
      .kpi dd { margin: 4px 0 0; font-size: 26px; font-weight: 800; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }
      .kpi dd small { font-size: 12px; font-weight: 600; color: var(--muted); margin-left: 4px; }
      h2 { margin: 34px 0 12px; font-size: 19px; letter-spacing: -0.02em; }
      h2 small { font-weight: 500; color: var(--muted); font-size: 13px; margin-left: 8px; letter-spacing: 0; }
      .panel { background: var(--surface); border: 1px solid var(--line); border-radius: 12px; padding: 18px; }
      .grid2 { display: grid; grid-template-columns: 1.2fr 1fr; gap: 16px; }
      .kinds { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 10px; }
      .kinds li { display: grid; grid-template-columns: 96px 1fr 52px 40px; gap: 10px; align-items: center; font-size: 13px; }
      .kind__label { color: var(--ink-2); font-weight: 700; }
      .kind__bar { height: 10px; border-radius: 5px; background: #eef1f4; overflow: hidden; }
      .kind__bar span { display: block; height: 100%; background: linear-gradient(90deg, #2f8f9c, #0f5c6b); border-radius: 5px; }
      .kinds b { text-align: right; font-variant-numeric: tabular-nums; }
      .kind__pct { text-align: right; color: var(--muted); font-size: 12px; font-variant-numeric: tabular-nums; }
      .hist { list-style: none; margin: 0; padding: 0; display: flex; align-items: flex-end; gap: 10px; height: 160px; }
      .hist li { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%; gap: 4px; }
      .hist__col { width: 100%; flex: 1; display: flex; align-items: flex-end; background: #f0f3f6; border-radius: 6px 6px 0 0; overflow: hidden; }
      .hist__col span { width: 100%; background: #b7d3d8; border-radius: 6px 6px 0 0; min-height: 2px; }
      .hist b { font-size: 12px; font-variant-numeric: tabular-nums; }
      .hist__label { color: var(--muted); font-size: 11.5px; }
      .tags { display: flex; flex-wrap: wrap; gap: 8px; }
      .tag { display: inline-flex; align-items: center; gap: 6px; height: 30px; padding: 0 11px; border-radius: 999px; background: var(--accent-soft); color: var(--accent); font-size: 12.5px; font-weight: 700; }
      .tag b { font-variant-numeric: tabular-nums; }
      .toolbar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }
      .toolbar input, .toolbar select { min-height: 42px; padding: 0 12px; border: 1px solid #cfd6df; border-radius: 8px; background: #fff; font-size: 14px; }
      .toolbar input { flex: 1 1 220px; }
      .toolbar span { color: var(--muted); font-size: 13px; font-variant-numeric: tabular-nums; }
      .table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); }
      table { width: 100%; border-collapse: collapse; font-size: 13px; }
      th, td { padding: 9px 12px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
      th { position: sticky; top: 0; background: #fafbfc; color: var(--muted); font-size: 11.5px; font-weight: 800; letter-spacing: 0.03em; white-space: nowrap; cursor: pointer; user-select: none; }
      th:focus-visible { outline-offset: -3px; }
      td.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
      td.name { font-weight: 600; min-width: 220px; }
      td.name small { display: block; color: var(--muted); font-weight: 500; font-family: var(--mono); font-size: 11px; }
      .pill { display: inline-flex; align-items: center; height: 22px; padding: 0 8px; border-radius: 5px; font-size: 11.5px; font-weight: 800; white-space: nowrap; }
      .pill-doc { background: #e7f5ec; color: #0d6b39; }
      .pill-scan { background: #fdeaea; color: #a32222; }
      .pill-enc { background: #fff3e0; color: #8a4b00; }
      .pill-other { background: #eef1f5; color: #475467; }
      .pill-fake { background: #fde8d7; color: #8a3b00; }
      .flag { display: inline-block; margin: 1px 4px 1px 0; padding: 1px 6px; border-radius: 4px; background: #f2f4f7; color: #475467; font-size: 11px; font-weight: 600; }
      .dups, .errs { margin: 0; padding-left: 18px; color: var(--ink-2); font-size: 13.5px; }
      .dups li, .errs li { margin-bottom: 10px; }
      .dups code { font-family: var(--mono); background: #f2f4f7; padding: 1px 6px; border-radius: 4px; font-size: 12px; }
      .dups ul { margin: 4px 0 0; padding-left: 16px; font-family: var(--mono); font-size: 12px; color: var(--muted); }
      .empty { color: var(--muted); font-size: 13px; }
      footer { border-top: 1px solid var(--line); background: var(--surface); padding: 26px 0 40px; }
      .foot { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 24px; }
      footer h3 { margin: 0 0 6px; font-size: 12.5px; font-weight: 800; }
      footer p { margin: 0; color: var(--muted); font-size: 12.5px; line-height: 1.7; }
      .foot-bottom { margin-top: 20px; padding-top: 14px; border-top: 1px solid var(--line); display: flex; justify-content: space-between; gap: 14px; flex-wrap: wrap; color: var(--muted); font-size: 12px; }
      @media (max-width: 900px) {
        .kpi { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .grid2, .foot { grid-template-columns: minmax(0, 1fr); }
      }
      @media (max-width: 560px) {
        .wrap { padding-inline: 16px; }
        th, td { padding: 8px; }
      }
      @media (prefers-reduced-motion: reduce) {
        * { transition: none !important; animation: none !important; }
      }
      @media print {
        body { background: #fff; }
        .toolbar, .btn { display: none !important; }
        .table-wrap { border: 0; }
        h2 { break-after: avoid; }
      }
    </style>
  </head>
  <body>
    <header>
      <div class="wrap head">
        <div>
          <p class="eyebrow">PDF Batch Analyzer</p>
          <h1>PDF 일괄 분석 결과 <span>{{ROOT}} · {{GENERATED}} 생성</span></h1>
        </div>
        {{CSV_LINK}}
      </div>
    </header>

    <main class="wrap">
      <dl class="kpi">
        <div><dt>PDF 파일</dt><dd>{{FILES}}<small>개</small></dd></div>
        <div><dt>총 페이지</dt><dd>{{PAGES}}<small>쪽</small></dd></div>
        <div><dt>총 용량</dt><dd>{{SIZE}}</dd></div>
        <div><dt>OCR 필요</dt><dd>{{SCANNED}}<small>건 · {{SCANNED_PAGES}}쪽</small></dd></div>
      </dl>

      <h2>종류 분포 <small>전자문서 {{DIGITAL}} · 스캔 {{SCANNED}} · 암호화 {{ENCRYPTED}} · 미확인 {{UNKNOWN}}</small></h2>
      <div class="grid2">
        <div class="panel">
          <ul class="kinds">
            {{KIND_ROWS}}
          </ul>
        </div>
        <div class="panel">
          <ul class="hist">
            {{HIST_ROWS}}
          </ul>
          <p class="empty" style="margin: 8px 0 0">페이지 수 분포</p>
        </div>
      </div>

      <h2>주의 표시 <small>중복 묶음 {{DUPS}}개 · 이름과 내용이 다른 파일 {{DISGUISED}}건</small></h2>
      <div class="panel"><div class="tags">{{FLAG_TAGS}}</div></div>

      <h2>파일 목록 <small id="visible-count"></small></h2>
      <div class="toolbar">
        <input id="q" type="search" placeholder="파일명·경로로 찾기" aria-label="파일 검색" />
        <select id="kind" aria-label="종류 필터">
          <option value="">모든 종류</option>
          <option>전자문서</option>
          <option>스캔(OCR 필요)</option>
          <option>암호화</option>
          <option>형식 위장</option>
          <option>페이지 미확인</option>
          <option>본문 미확인</option>
        </select>
        <select id="flag" aria-label="표시 필터">
          <option value="">모든 표시</option>
          <option>OCR 필요</option>
          <option>암호화</option>
          <option>대용량</option>
          <option>파일명 주의</option>
          <option>형식 위장</option>
          <option>오류</option>
        </select>
        <span id="count"></span>
      </div>
      <div class="table-wrap">
        <table id="tbl">
          <thead>
            <tr>
              <th scope="col" data-sort="name" tabindex="0">파일</th>
              <th scope="col" data-sort="kind" tabindex="0">종류</th>
              <th scope="col" data-sort="pages" tabindex="0">페이지</th>
              <th scope="col" data-sort="size" tabindex="0">용량(MB)</th>
              <th scope="col" data-sort="text" tabindex="0">쪽당 글자</th>
              <th scope="col">표시</th>
            </tr>
          </thead>
          <tbody id="rows"></tbody>
        </table>
      </div>

      <h2>같은 내용의 파일</h2>
      <div class="panel"><ul class="dups">{{DUP_LIST}}</ul></div>

      <h2>읽지 못한 파일</h2>
      <div class="panel"><ul class="errs">{{ERR_LIST}}</ul></div>
    </main>

    <footer>
      <div class="wrap">
        <div class="foot">
          <div>
            <h3>PDF 일괄 분석기</h3>
            <p>파일을 밖으로 보내지 않고 이 컴퓨터에서만 읽습니다. 원 세션(2026-06-24)의 “보안이 중요하고 표가 많은 한국어 스캔 PDF” 요구에서 출발했습니다.</p>
          </div>
          <div>
            <h3>같이 보기</h3>
            <p>CSV는 엑셀에서 바로 열립니다(utf-8-sig). JSON은 다른 도구에 넘길 때 씁니다.</p>
          </div>
          <div>
            <h3>한계</h3>
            <p>글자 수는 PDF 안의 텍스트 레이어만 셉니다. 스캔본은 OCR을 거치기 전까지 0에 가깝습니다. 표 구조·이미지는 세지 않습니다.</p>
          </div>
        </div>
        <div class="foot-bottom">
          <span>생성 {{GENERATED}} · pdfbatch</span>
          <span>{{ROOT}}</span>
        </div>
      </div>
    </footer>

    <script id="data" type="application/json">{{DATA_JSON}}</script>
    <script>
      (function () {
        var data = JSON.parse(document.getElementById("data").textContent);
        var files = data.files;
        var tbody = document.getElementById("rows");
        var q = document.getElementById("q");
        var kindSel = document.getElementById("kind");
        var flagSel = document.getElementById("flag");
        var count = document.getElementById("count");
        var visibleCount = document.getElementById("visible-count");
        var sortKey = "pages";
        var sortDir = -1;

        function pillClass(kind) {
          if (kind === "전자문서") return "pill pill-doc";
          if (kind === "스캔(OCR 필요)") return "pill pill-scan";
          if (kind === "암호화") return "pill pill-enc";
          if (kind === "형식 위장") return "pill pill-fake";
          return "pill pill-other";
        }

        function cell(text, cls) {
          var td = document.createElement("td");
          if (cls) td.className = cls;
          if (text instanceof Node) td.appendChild(text);
          else td.textContent = text;
          return td;
        }

        function render() {
          var term = q.value.trim().toLowerCase();
          var list = files.filter(function (f) {
            if (term && (f.name + " " + f.path).toLowerCase().indexOf(term) === -1) return false;
            if (kindSel.value && f.kind !== kindSel.value) return false;
            if (flagSel.value && f.flags.indexOf(flagSel.value) === -1) return false;
            return true;
          });
          list.sort(function (a, b) {
            var va = a[sortKey];
            var vb = b[sortKey];
            if (typeof va === "string" || typeof vb === "string") {
              return String(va).localeCompare(String(vb), "ko") * sortDir;
            }
            return ((va || 0) - (vb || 0)) * sortDir;
          });
          tbody.textContent = "";
          list.forEach(function (f) {
            var tr = document.createElement("tr");
            var name = document.createElement("div");
            name.textContent = f.name;
            if (f.dir && f.dir !== ".") {
              var sub = document.createElement("small");
              sub.textContent = f.dir;
              name.appendChild(sub);
            }
            if (f.note) {
              var note = document.createElement("small");
              note.textContent = f.note;
              note.style.color = "#a4541a";
              name.appendChild(note);
            }
            tr.appendChild(cell(name, "name"));
            var kindTd = document.createElement("td");
            var pill = document.createElement("span");
            pill.className = pillClass(f.kind);
            pill.textContent = f.kind;
            kindTd.appendChild(pill);
            tr.appendChild(kindTd);
            tr.appendChild(cell(f.pages || "—", "num"));
            tr.appendChild(cell(f.size < 0.1 ? "<0.1" : f.size.toFixed(1), "num"));
            tr.appendChild(cell(f.text === null || f.text === undefined ? "—" : f.text, "num"));
            var flagTd = document.createElement("td");
            if (f.flags.length) {
              f.flags.forEach(function (flag) {
                var span = document.createElement("span");
                span.className = "flag";
                span.textContent = flag;
                flagTd.appendChild(span);
              });
            } else {
              flagTd.textContent = "—";
              flagTd.className = "empty";
            }
            tr.appendChild(flagTd);
            tbody.appendChild(tr);
          });
          count.textContent = list.length + " / " + files.length + "건";
          if (visibleCount) visibleCount.textContent = list.length + "건 표시";
        }

        Array.prototype.forEach.call(document.querySelectorAll("th[data-sort]"), function (th) {
          function toggle() {
            var key = th.dataset.sort;
            if (sortKey === key) sortDir = -sortDir;
            else {
              sortKey = key;
              sortDir = key === "name" || key === "kind" ? 1 : -1;
            }
            render();
          }
          th.addEventListener("click", toggle);
          th.addEventListener("keydown", function (e) {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              toggle();
            }
          });
        });

        q.addEventListener("input", render);
        kindSel.addEventListener("change", render);
        flagSel.addEventListener("change", render);
        render();
      })();
    </script>
  </body>
</html>
"""
