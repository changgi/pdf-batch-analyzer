/*!
 * KO/EN bilingual switch — dictionary overlay, zero network requests.
 *
 *   <script src="i18n.js" data-theme="light" data-slot=".topbar__inner" defer></script>
 *
 * Reads ?lang=en · writes <html lang="en" data-lang="en"> so hub-nav.js follows.
 * The KO/EN control sits in the page header (data-slot) and falls back to a fixed pill.
 * Dictionary keys are Korean strings exactly as rendered; values are the English edition.
 * Inline markup (<em>, <b>, <a>) is allowed in values.
 */
(function () {
  'use strict';

  var DICT = {
"# 보고서 위치·이름 지정": "# report location and name",
"# 빠르게(텍스트 추출 생략) · 개인 폴더 제외": "# faster (skip text extraction) · leave out personal folders",
"# 설치 확인": "# verify the install",
"# 폴더 하나": "# one folder",
"(속도 때문).": "(for speed).",
"--exclude 패턴": "--exclude PATTERN",
"2026-06-24 세션의 요구 — “보안이 중요하고, 타자체 스캔본에 표가 많은 한국어 PDF” — 에서 출발했습니다. 표 구조까지 읽는 OCR은 일부러 넣지 않았습니다. 대신 어떤 파일을 OCR에 넘겨야 하는지 를 먼저 가려냅니다.": "It started from a request in a 2026-06-24 session — “security matters, and the scans are in another typeface with a lot of tables, in Korean”. OCR that also reads table structure was left out on purpose. Instead it works out which files should go to OCR first.",
"2026-06-24 세션의 요구 — “보안이 중요하고, 타자체 스캔본에 표가 많은 한국어 PDF” — 에서 출발했습니다. 표 구조까지 읽는 OCR은 일부러 넣지 않았습니다. 대신 어떤 파일을 OCR에 넘겨야 하는지를 먼저 가려냅니다.": "It started from a request in a 2026-06-24 session — “security matters, and the scans are in another typeface with a lot of tables, in Korean”. OCR that also reads table structure was left out on purpose. Instead it works out which files should go to OCR first.",
"2026-06-29 Claude 세션의 “1000개 PDF 파일 분석 프로그램” 요구를, 원본 코드가 남아 있지 않아 같은 목적·같은 제약(로컬 전용)으로 다시 세운 도구입니다.": "Rebuilt from a 2026-06-29 request for “a program that analyses 1,000 PDF files”. The original code was gone, so it was rebuilt to the same purpose and the same constraint — local only.",
"7Z 압축": "7Z archive",
"<폴더>/_analysis/ 에 pdf-report.html·.csv·.json 이 생깁니다.": "<code>&lt;folder&gt;/_analysis/</code> then holds pdf-report.html, .csv and .json.",
"BMP 이미지": "BMP image",
"EPUB 전자책": "EPUB book",
"Excel 문서": "Excel document",
"FLAC 오디오": "FLAC audio",
"GIF 이미지": "GIF image",
"GZIP 압축": "GZIP archive",
"HTML 웹 페이지": "HTML page",
"HTML(검색·정렬·필터), CSV(엑셀), JSON(다른 도구)을 한 번에 만듭니다.": "Builds HTML (search, sort, filter), CSV (Excel) and JSON (other tools) in one run.",
"JPEG 이미지": "JPEG image",
"JSON 데이터": "JSON data",
"MIT. pypdf 는 BSD, reportlab 은 BSD(테스트용 샘플 생성에만). © 2026 송창기 · 기록관리 × AI.": "MIT. pypdf is BSD, reportlab is BSD (sample generation for tests only). © 2026 Song Chang-gi · Records × AI.",
"MKV/WebM 영상": "MKV/WebM video",
"MP3 오디오": "MP3 audio",
"MP4 영상": "MP4 video",
"OCR은 하지 않습니다.": "It does not run OCR.",
"OGG 오디오": "OGG audio",
"PDF 1000개를,": "1,000 PDFs,",
"PDF Batch Analyzer · 로컬 전용": "PDF Batch Analyzer · local only",
"PDF 일괄 분석 보고서 화면 — 파일 5개, 총 202쪽, 종류 분포와 페이지 분포, 파일 목록 표": "PDF batch report screen — 5 files, 202 pages in all, type and page distribution, and a file table",
"PDF 일괄 분석기": "PDF Batch Analyzer",
"PDF 일괄 분석기 v1.1.0": "PDF Batch Analyzer v1.1.0",
"PDF 정상": "PDF ok",
"PDF 파일을 여기에 끌어다 놓거나": "Drop PDF files here, or",
"PDF를 고르면 파일마다 내용 형식을 표시합니다.": "Choose a PDF and each file's real format is shown.",
"PNG 이미지": "PNG image",
"PowerPoint 문서": "PowerPoint document",
"RAR 압축": "RAR archive",
"README": "README",
"RIFF 미디어": "RIFF media",
"SHA-256으로 같은 내용의 파일을 묶고, 지워서 되찾을 수 있는 용량을 계산합니다.": "Groups files with identical content by SHA-256 and works out the space you get back by deleting them.",
"TIFF 이미지": "TIFF image",
"Word 문서": "Word document",
"XML 문서": "XML document",
"ZIP 압축": "ZIP archive",
"pip install pypdf — 없으면 바이트만 읽는 간이 모드로 동작합니다.": "<code>pip install pypdf</code> — without it the tool runs in a byte-only lite mode.",
"pypdf 없이도 동작": "works without pypdf",
"python -m pdfbatch scan ./기록물": "python -m pdfbatch scan ./records",
"python -m pdfbatch scan ./기록물 --no-text \\ --exclude '*/개인/*' --workers 8": "python -m pdfbatch scan ./records --no-text \\ --exclude '*/personal/*' --workers 8",
"python -m pdfbatch scan ./기록물 \\ --out ./_분석 --name 2026-상반기": "python -m pdfbatch scan ./records \\ --out ./_analysis --name 2026-H1",
"v1.1.0 · 최종 갱신 2026-12-08 · 테스트 28건 · 형식 위장 탐지 · UI 100.0 A+": "v1.1.0 · last updated 2026-12-08 · 28 tests · disguised formats caught · UI 100.0 A+",
"“암호화”로 표시하고 넘어갑니다.": "They are marked “encrypted” and skipped.",
"↑ 누르면 실제 보고서가 열립니다 (샘플 5개 파일 · 202쪽).": "Click ↑ to open the real report (5 sample files · 202 pages).",
"개 · 낭비": " · wasted",
"개 · 총": " · pages",
"검사는 docs/magic-sniff.js 가 하고, 같은 표를 pdfbatch/magic.py 가 CLI·보고서에서 씁니다. 둘이 같은 답을 내는지는 테스트가 대조합니다.": "The check runs in <code>docs/magic-sniff.js</code>, and the same table is used by <code>pdfbatch/magic.py</code> in the CLI and reports. Tests compare the two answers.",
"검사한 파일이 없습니다": "No files checked",
"과장하지 않으려고 못 하는 일을 먼저 적습니다.": "To avoid overstating, here is what it cannot do.",
"구형 오피스 문서(DOC/XLS/PPT/HWP)": "legacy Office file (DOC/XLS/PPT/HWP)",
"내용: PDF": "content: PDF",
"넘어온 지시에 맞는 PDF를 골라 주세요.": "Choose the PDFs that match the instruction you were given.",
"네트워크를 쓰지 않습니다": "It does not use the network",
"대기": "Waiting",
"동시에 읽을 파일 수(기본 4). 디스크가 빠르면 8~16이 이득입니다.": "Files read at the same time (default 4). On a fast disk, 8–16 pays off.",
"라이선스 · 저작권": "License & copyright",
"무엇을": "What it does",
"무엇을 봐 주는가": "What it does for you",
"바로 가기": "Shortcuts",
"보고서": "Report",
"보고서 3종": "Three reports",
"보고서 저장 위치와 파일 이름.": "Where the report goes and what it is called.",
"보고서: 기록물/_analysis/pdf-report.html": "report: records/_analysis/pdf-report.html",
"보고서는 이렇게 생겼습니다": "This is what the report looks like",
"보관 폴더에는 확장자만 .pdf 로 바꾼 PNG·ZIP·HWPX·HTML이 섮여 있습니다. 그 파일은 \"읽지 못한 PDF\"로 조용히 넘어가고, 그 실패가 나중에 OCR 비용·보존기간 산정에서 티가 납니다. 파일을 열기 전에 앞 4KB만 보고 이름과 내용이 다르면 바로 경고 합니다.": "Records folders carry PNG, ZIP, HWPX and HTML files that were simply renamed to <code>.pdf</code>. They pass silently as “a PDF we could not read”, and that failure surfaces later in OCR cost and retention estimates. Before opening a file it reads the first 4 KB and <strong>warns at once when the name and the content disagree</strong>.",
"보관 폴더에는 확장자만 .pdf 로 바꾼 PNG·ZIP·HWPX·HTML이 섮여 있습니다. 그 파일은 \"읽지 못한 PDF\"로 조용히 넘어가고, 그 실패가 나중에 OCR 비용·보존기간 산정에서 티가 납니다. 파일을 열기 전에 앞 4KB만 보고 이름과 내용이 다르면 바로 경고합니다.": "Records folders carry PNG, ZIP, HWPX and HTML files that were simply renamed to <code>.pdf</code>. They pass silently as “a PDF we could not read”, and that failure surfaces later in OCR cost and retention estimates. Before opening a file it reads the first 4 KB and <strong>warns at once when the name and the content disagree</strong>.",
"분석 1000/1000": "scanned 1000/1000",
"붙임_서식.pdf": "attachment_form.pdf",
"설명": "Description",
"설치 없이 확인하려면 python -m pdfbatch selfcheck — 샘플 PDF를 만들어 전 과정을 돌립니다.": "To try it without installing, run <code>python -m pdfbatch selfcheck</code> — it builds sample PDFs and walks the whole pipeline.",
"송창기 포트폴리오 · 전시 47점": "Song Chang-gi portfolio · all 47",
"시작하기": "Get started",
"아직 검사한 파일이 없습니다": "No files checked yet",
"안내문.pdf": "notice.pdf",
"암호가 걸린 PDF는 열지 않습니다.": "It does not open encrypted PDFs.",
"암호화 37 · 미확인 0": "encrypted 37 · unknown 0",
"앞 4KB로는 형식을 알아내지 못했습니다(드문 형식이거나 손상).": "The first 4 KB did not identify the format (rare or damaged).",
"여러 번 쓸 수 있습니다(": "Can be given more than once (",
"예시 보고서": "Sample report",
"예시 보고서 보기": "See a sample report",
"예시로 확인하기": "Try the sample",
"옵션": "Option",
"이름만 .pdf 인 파일을 먼저 골라냅니다": "It picks out the files that are only named .pdf first",
"이미지·첨부 개수는 세지 않습니다": "It does not count images or attachments",
"이어서 분석": "Continue analysis",
"읽는 중 문제가 생겼습니다. 파일을 다시 골라 주세요.": "Something went wrong while reading. Please choose the files again.",
"저장소": "Repository",
"저장소 ↗": "Repository ↗",
"저장소를 받고 python -m pdfbatch scan <폴더> 실행.": "Clone the repository and run <code>python -m pdfbatch scan &lt;folder&gt;</code>.",
"전자문서 / 스캔": "Digital-born / scan",
"전자문서 612 · 스캔(OCR 필요) 351 ( 21,004쪽 )": "digital-born 612 · scans (OCR needed) 351 (21,004 pages)",
"주요 섹션": "Main sections",
"주요 옵션": "Main options",
"중복 묶음": "duplicate sets",
"중복·낭비": "Duplicates & waste",
"지원).": "supported).",
"쪽 ·": " ·",
"쪽당 글자 수를 보고 OCR이 필요한 스캔본을 골라냅니다. 쪽수까지 함께 집계합니다.": "Counts characters per page to pick out the scans that need OCR, and totals their pages too.",
"출처": "Source",
"테스트 28건": "28 tests",
"텍스트": "text",
"텍스트 레이어의 글자 수만 셉니다. 스캔본은 OCR 전까지 0쪽에 가깝게 나옵니다.": "It counts characters in the text layer only, so a scan reads as close to zero pages until OCR runs.",
"텍스트 추출을 건너뜁니다. 쪽수·암호화·중복만 볼 때 훨씬 빠릅니다.": "Skips text extraction. Much faster when you only need pages, encryption and duplicates.",
"파이썬 3.10 이상. pypdf 는 권장이지만 필수는 아닙니다.": "Python 3.10 or newer. pypdf is recommended, not required.",
"파일": "files",
"파일 경로·이름·내용이 어디로도 전송되지 않습니다. 외부 API·텔레메트리·자동 업데이트 확인이 없습니다. 보고서는 로컬 HTML이고, 파일 이름은 전부 이스케이프해 넣습니다(악성 파일명 테스트 포함).": "No file path, name or content is sent anywhere. There is no external API, no telemetry and no update check. The report is local HTML, and every file name is escaped (malicious file names are in the tests).",
"파일 고르기": "Choose files",
"파일 앞 4KB만 이 브라우저에서 읽습니다 — 업로드도 전송도 없음": "read just the first 4 KB in this browser — no upload, no transfer",
"파일 하나로 끝나는 HTML입니다. 서버도, 외부 스크립트도 필요 없고, 열어서 검색·정렬·필터만 하면 됩니다. 아래 이미지는 저장소의 samples/demo 를 실제로 분석한 결과입니다.": "One self-contained HTML file: no server, no external script — open it and search, sort and filter. The image below comes from really analysing <code>samples/demo</code> in the repository.",
"파일 하나로 끝나는 HTML입니다. 서버도, 외부 스크립트도 필요 없고, 열어서 검색·정렬·필터만 하면 됩니다. 아래 이미지는 저장소의 samples/demo를 실제로 분석한 결과입니다.": "One self-contained HTML file: no server, no external script — open it and search, sort and filter. The image below comes from really analysing <code>samples/demo</code> in the repository.",
"파일마다 쪽수와 크기, PDF 버전, 수정 시각을 기록하고 합계를 냅니다.": "Records pages, size, PDF version and modified time per file, then totals them.",
"파일은 밖으로 나가지 않습니다": "Files never leave this machine",
"판별 불가": "Unidentified",
"페이지 수, 전자문서와 스캔 구분, OCR이 필요한 쪽수, 같은 파일과 낭비 용량까지 — 파일은 이 컴퓨터 밖으로 나가지 않습니다.": "Page counts, digital-born versus scans, the pages that need OCR, duplicate files and wasted space — and nothing leaves this computer.",
"페이지·용량": "Pages & size",
"폐쇄망·내부망에서 쓰는 것이 원래 목적입니다. 설치도 pip install pypdf 한 줄, 나머지는 표준 라이브러리입니다.": "It was built for closed and internal networks. Installation is one line, <code>pip install pypdf</code>; everything else is the standard library.",
"표 구조를 읽지 않습니다.": "It does not read table structure.",
"표 인식이 필요하면 PaddleOCR PP-Structure 같은 별도 도구로 넘기세요 — 이 도구는 그 대상을 골라 줍니다.": "When you need table recognition, hand the file to a tool such as PaddleOCR PP-Structure — this one picks which files to hand over.",
"표지_스캔.pdf": "cover_scan.pdf",
"한 번에 점검합니다.": "checked in one pass.",
"한계": "Limits",
"한계와 안전": "Limits and safety",
"한글 문서(HWPX)": "Hangul document (HWPX)",
"형식 위장": "Disguised",
"형식 위장 검사 결과에서 이어가기": "carry on from the format check",
"형식 위장 탐지": "disguised formats caught",
"확장자 검사": "Format check",
"📝 처리방침 개정 대조 ↗": "📝 Privacy-policy redline ↗",
"🔗 이어서": "🔗 Continue",
"🛡️ aic로 무결성 검사 ↗": "🛡️ Check integrity with aic ↗"
};
  var RULES = [["(\\d+)개 중 형식 위장 (\\d+)건 · 정상 (\\d+)건", "g", "$1 files · disguised $2 · ok $3"], ["이름은 ([^ ]*) 이지만 내용은 (.*?)입니다", "g", "Name says $1 but the content is $2"], ["이 도구는 파일을 이 컴퓨터 밖으로 보내지 않습니다 — 넘어온 이름 “([^”]*)”의 PDF를 골라 형식 검사를 시작하세요\\.", "g", "This tool never sends files off this computer — choose the PDF named “$1” and start the format check."], ["이어받은 질의 “([^”]*)”", "g", "Carried query “$1”"], ["지금 “([^”]*)”", "g", "now “$1”"]];
  var TITLE_EN = "PDF Batch Analyzer | Check 1,000 PDFs in one pass, on your own machine";
  var META_EN = {"description": "A local tool that reads every PDF in a folder and reports page counts, digital-born versus scans, OCR need, duplicates and wasted space as HTML, CSV and JSON. Files never leave your machine.", "og:title": "PDF Batch Analyzer", "og:description": "Pages, OCR need and duplicates across 1,000 PDFs in one pass — local only, with HTML, CSV and JSON reports.", "twitter:title": "PDF Batch Analyzer", "twitter:description": "Pages, OCR need and duplicates across 1,000 PDFs in one pass — local only, with HTML, CSV and JSON reports."};
  var SITE_CSS = "";

  var KO = /[\uac00-\ud7af]/;
  var KO_G = /[\uac00-\ud7af]/g;
  var script = document.currentScript || document.querySelector('script[src*="i18n.js"]');
  var ds = (script && script.dataset) || {};
  var theme = ds.theme || 'light';
  var slotSel = ds.slot || '';

  var params;
  try { params = new URLSearchParams(location.search); } catch (e) { params = null; }

  /* ── 접속 환경 자동 언어 (2026-12-08) ──────────────────────────────────────
     우선순위: ① ?lang=ko|en  ② KO|EN 을 직접 눌러 저장한 localStorage  ③ 자동 판별.
     시간대가 Asia/Seoul 이거나 브라우저 언어가 ko* 이면 한국어, 그 외(해외 시간대 +
     비한국어 브라우저)면 영어. 외부 네트워크 요청 없음 — Intl·localStorage 만 쓴다. */
  var LKEY = 'ls-lang:' + (location.pathname.split('/')[1] || 'root');
  var qLang = '', savedLang = '';
  try { qLang = String((params && params.get('lang')) || '').toLowerCase(); } catch (e) { qLang = ''; }
  try { savedLang = String(localStorage.getItem(LKEY) || '').toLowerCase(); } catch (e) { savedLang = ''; }

  function autoLang() {
    try {
      var tz = '';
      try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) { tz = ''; }
      var nl = ((navigator.languages && navigator.languages[0]) || navigator.language || '').toLowerCase();
      if (tz === 'Asia/Seoul' || nl.indexOf('ko') === 0) return 'ko';
    } catch (e) { /* noop */ }
    return 'en';
  }

  var LANG = (qLang === 'ko' || qLang === 'en') ? qLang
           : (savedLang === 'ko' || savedLang === 'en') ? savedLang
           : autoLang();
  var isEN = LANG === 'en';

  /* 자동으로 정한 언어도 주소에 반영한다 — 일부 앱 스크립트가 ?lang= 을 직접 읽어
     데이터 라벨·영문 스냅샷을 고르기 때문(예: regional-balance-finder·semi-dashboard).
     방문 기록을 늘리지 않도록 replaceState 로만 바꾼다. */
  if (!qLang) {
    try {
      var u0 = new URL(location.href);
      u0.searchParams.set('lang', LANG);
      history.replaceState(null, '', u0.pathname + (u0.search || '') + u0.hash);
    } catch (e) { /* noop */ }
  }

  /* KO|EN 을 직접 누르면 그 선택을 저장한다 — 해외에서도 한국어로 고정되고 다음 방문에도 유지된다 */
  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('.ls a[lang], #lang-switch a[lang]') : null;
    if (!a) return;
    var v = String(a.getAttribute('hreflang') || a.getAttribute('lang') || '').toLowerCase();
    if (v !== 'ko' && v !== 'en') return;
    try { localStorage.setItem(LKEY, v); } catch (e) { /* noop */ }
  }, true);

  function norm(s) { return String(s == null ? '' : s).replace(/\s+/g, ' ').trim(); }

  function lookup(s) {
    var k = norm(s);
    if (!k || !KO.test(k)) return null;
    return Object.prototype.hasOwnProperty.call(DICT, k) ? DICT[k] : null;
  }

  /* Dynamic strings (counts, dates, numbers) — an ordered rule list per site. */
  /* 억원 → KRW with a readable magnitude (437억원 → KRW 43.7bn, 74,000억원 → KRW 7.4tn). */
  function eok(n) {
    if (!isFinite(n)) return null;
    var v, u;
    if (n >= 10000) { v = n / 10000; u = 'tn'; }
    else if (n >= 10) { v = n / 10; u = 'bn'; }
    else { v = n * 100; u = 'm'; }
    var d = v >= 100 ? 0 : 1;
    return 'KRW ' + v.toFixed(d).replace(/\.0$/, '') + u;
  }

  function ruleify(s) {
    if (!KO.test(s)) return null;
    var out = s;
    for (var i = 0; i < RULES.length; i++) {
      var r = RULES[i], fmt = r[3] || '';
      try {
        if (fmt === 'eok') {
          out = out.replace(new RegExp(r[0], r[1] || 'g'), function (m, g1) {
            var t = eok(parseFloat(String(g1).replace(/,/g, '')));
            return t == null ? m : t;
          });
        } else {
          out = out.replace(new RegExp(r[0], r[1] || 'g'), r[2]);
        }
      } catch (e) { /* noop */ }
    }
    /* Accept a partial rule pass when most of the Korean is gone — the echo of a
       user's own query (?q=진료기록부) legitimately stays in Korean. */
    if (out === s) return null;
    var before = (s.match(KO_G) || []).length, after = (out.match(KO_G) || []).length;
    return !after || after <= before * 0.4 ? out : null;
  }

  var ATTRS = ['placeholder', 'aria-label', 'title', 'alt', 'aria-description'];

  function applyAttrs(root) {
    var els = root.querySelectorAll('[placeholder],[aria-label],[title],[alt],[aria-description]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      for (var j = 0; j < ATTRS.length; j++) {
        var a = ATTRS[j], v = el.getAttribute(a);
        if (!v || !KO.test(v)) continue;
        var t = lookup(v) || ruleify(v);
        if (t != null) el.setAttribute(a, t);
      }
    }
  }

  /* A text node inside <pre>/<code> can hold several lines; translate line by line so the
     terminal layout and its indentation survive. */
  function applyLines(n) {
    var raw = n.nodeValue;
    if (raw.indexOf('\n') < 0) return null;
    var lines = raw.split('\n'), hit = false;
    for (var i = 0; i < lines.length; i++) {
      var m = lines[i].match(/^(\s*)([\s\S]*?)(\s*)$/);
      if (!m || !KO.test(m[2])) continue;
      var t = lookup(m[2]) || ruleify(m[2]);
      if (t != null) { lines[i] = m[1] + t + m[3]; hit = true; }
    }
    return hit ? lines.join('\n') : null;
  }

  function applyTextNodes(root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var jobs = [], n, t, r;
    while ((n = walker.nextNode())) {
      if (!n.nodeValue || !KO.test(n.nodeValue)) continue;
      t = lookup(n.nodeValue);
      if (t != null) { jobs.push([n, t, 1]); continue; }
      var pl = applyLines(n);
      if (pl != null) { jobs.push([n, pl, 0]); continue; }
      r = ruleify(n.nodeValue);
      if (r != null) jobs.push([n, r, 0]);
    }
    for (var i = 0; i < jobs.length; i++) {
      if (!jobs[i][2]) { jobs[i][0].nodeValue = jobs[i][1]; continue; }
      var raw = jobs[i][0].nodeValue;
      var lead = (raw.match(/^\s*/) || [''])[0];
      var trail = (raw.match(/\s*$/) || [''])[0];
      jobs[i][0].nodeValue = lead + jobs[i][1] + trail;
    }
  }

  /* Block pass: a sentence split by inline markup (<b>, <br>, <em>) is matched whole.
     Interactive or media descendants are never replaced unless the EN edition carries
     its own <a> markup, so links, buttons, images and players keep working. */
  var BLOCK_SEL = 'h1,h2,h3,h4,h5,h6,p,li,td,th,summary,figcaption,dt,dd,blockquote,caption,label,div,strong,em,b,small';
  var GUARD = 'a,button,input,select,textarea,img,svg,video,iframe,audio,[role="button"],[onclick]';

  function applyBlocks(root) {
    var els = root.querySelectorAll(BLOCK_SEL);
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (!el.children.length) continue;
      if (!KO.test(el.textContent)) continue;
      var t = lookup(el.innerText) || lookup(el.textContent);
      if (t == null) continue;
      if (el.querySelector(GUARD) && t.indexOf('<a ') === -1 && t.indexOf('<button') === -1) continue;
      el.innerHTML = t;
    }
  }

  function setMeta() {
    if (!isEN) return;
    if (TITLE_EN && document.title !== TITLE_EN) document.title = TITLE_EN;
    for (var k in META_EN) {
      if (!Object.prototype.hasOwnProperty.call(META_EN, k)) continue;
      var el = document.querySelector('meta[name="' + k + '"],meta[property="' + k + '"]');
      if (el) el.setAttribute('content', META_EN[k]);
    }
  }

  function applyAll() {
    applyBlocks(document.body);
    applyTextNodes(document.body);
    applyAttrs(document.body);
    setMeta();
    document.documentElement.lang = 'en';
    document.documentElement.setAttribute('data-lang', 'en');
  }

  /* ── KO/EN control — header slot, fixed pill as fallback ─────────────────── */
  var CSS = '' +
    '.ls{--ls-line:rgba(127,127,127,.42);--ls-hover:rgba(127,127,127,.14);--ls-on:rgba(127,127,127,.20);' +
    '--ls-ink:#0f172a;color:var(--ls-ink);' +
    'display:inline-flex;align-items:center;gap:0;flex:0 0 auto;padding:2px;border:1px solid var(--ls-line);' +
    'border-radius:999px;font:800 12px/1 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;' +
    'letter-spacing:.04em;vertical-align:middle}' +
    '.ls[data-ink="light"]{--ls-ink:#f5f7fa;--ls-line:rgba(255,255,255,.30);--ls-hover:rgba(255,255,255,.12);--ls-on:rgba(255,255,255,.18)}' +
    '.ls a{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;padding:0 10px;' +
    'border-radius:999px;color:var(--ls-ink);text-decoration:none;transition:background-color .18s,color .18s}' +
    '.ls a:hover{background:var(--ls-hover)}' +
    '.ls a:focus-visible{outline:2px solid currentColor;outline-offset:2px}' +
    '.ls a[aria-current="true"]{background:var(--ls-on);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:2px}' +
    '.ls-sep{width:1px;height:14px;background:var(--ls-line)}' +
    '.ls .ls-d{display:contents}' +
    '.ls .ls-m{display:none}' +
    '@media (max-width:640px){.ls .ls-d{display:none}.ls .ls-m{display:inline-flex}}' +
    /* 좁은 화면: 헤더 흐름에서 빠져 왼쪽 아래에 떠 있는다 (사이트 내비가 세로로 접히지 않게).
       backdrop-filter 가 걸린 헤더 안에서는 position:fixed 의 기준이 헤더가 되므로 body 로 옮겨 단다. */
    '.ls[data-placed="float"]{position:fixed;left:12px;bottom:12px;z-index:2147483000;--ls-ink:#f8fafc;' +
    '--ls-line:rgba(255,255,255,.30);--ls-hover:rgba(255,255,255,.14);--ls-on:rgba(255,255,255,.20);' +
    'background:rgba(18,22,30,.86);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);' +
    'box-shadow:0 6px 22px rgba(0,0,0,.28)}' +
    '#ls-fixed{position:fixed;left:12px;bottom:12px;z-index:2147483000;background:rgba(18,22,30,.82);' +
    'color:#f8fafc;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);box-shadow:0 6px 22px rgba(0,0,0,.28)}' +
    '#ls-fixed[data-inv="1"]{background:rgba(255,255,255,.9);color:#0f172a}' +
    '@media print{.ls,#ls-fixed{display:none}}';

  function hrefFor(lang) {
    var u;
    try { u = new URL(location.href); } catch (e) { return lang === 'en' ? '?lang=en' : '?'; }
    /* KO 도 ?lang=ko 로 남긴다 — 해외 접속자가 링크를 복사·북마크해도 한국어로 고정된다 */
    u.searchParams.set('lang', lang === 'en' ? 'en' : 'ko');
    return u.pathname + (u.search || '') + u.hash;
  }

  function esc(s) { return String(s).replace(/"/g, '%22').replace(/</g, '%3C'); }

  function buildSwitch() {
    if (document.getElementById('ls-fixed') || document.querySelector('.ls')) return;
    var st = document.createElement('style');
    st.textContent = CSS + SITE_CSS;
    document.head.appendChild(st);

    var box = document.createElement('div');
    box.className = 'ls';
    box.setAttribute('data-ink', ds.ink || 'dark');
    box.setAttribute('role', 'group');
    box.setAttribute('aria-label', 'Language / 언어');
    box.innerHTML =
      '<span class="ls-d">' +
      '<a href="' + esc(hrefFor('ko')) + '" lang="ko" hreflang="ko"' + (isEN ? '' : ' aria-current="true"') + '>KO</a>' +
      '<span class="ls-sep" aria-hidden="true"></span>' +
      '<a href="' + esc(hrefFor('en')) + '" lang="en" hreflang="en"' + (isEN ? ' aria-current="true"' : '') + '>EN</a>' +
      '</span>' +
      '<a class="ls-m" href="' + esc(hrefFor(isEN ? 'ko' : 'en')) + '" lang="' + (isEN ? 'ko' : 'en') + '"' +
      ' hreflang="' + (isEN ? 'ko' : 'en') + '" aria-label="' + (isEN ? '한국어로 보기' : 'View in English') + '">' +
      (isEN ? 'KO' : 'EN') + '</a>';

    var host = null;
    if (slotSel) {
      try { host = document.querySelector(slotSel); } catch (e) { host = null; }
    }

    function narrow() {
      try { return window.matchMedia('(max-width:640px)').matches; } catch (e) { return false; }
    }
    function place() {
      if (!host) { box.id = 'ls-fixed'; box.setAttribute('data-placed', 'float'); document.body.appendChild(box); return; }
      var float = narrow();
      var target = float ? document.body : host;
      if (box.parentNode !== target) target.appendChild(box);
      box.setAttribute('data-placed', float ? 'float' : 'header');
    }
    place();
    if (window.matchMedia) {
      try {
        var mq = window.matchMedia('(max-width:640px)');
        if (mq.addEventListener) mq.addEventListener('change', place);
        else if (mq.addListener) mq.addListener(place);
      } catch (e) { /* noop */ }
    }
  }

  function start() {
    if (isEN) applyAll();
    buildSwitch();
    if (!isEN) return;
    // dynamic content (React views, hub-nav, tab panels) — re-apply as it appears
    var pending = false;
    var obs = new MutationObserver(function () {
      if (pending) return;
      pending = true;
      setTimeout(function () { pending = false; applyAll(); }, 60);
    });
    obs.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  function boot() {
    var delay = Number(ds.delay || 0);
    if (ds.when === 'load') setTimeout(start, delay || 150);
    else start();
  }
  if (document.readyState === 'complete') boot();
  else if (ds.when === 'load') window.addEventListener('load', boot);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
