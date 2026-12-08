# PDF 일괄 분석기 (pdfbatch)

> 폴더 안의 PDF를 한 번에 읽어 **페이지 수 · 전자문서/스캔 구분 · OCR 필요 쪽수 · 중복 · 낭비 용량**을 정리하고
> HTML·CSV·JSON 보고서로 내놓는 **로컬 전용** 도구입니다.

- 라이브(문서·예시 보고서): <https://pdf-batch-analyzer.archives.ai.kr/>
- 저장소: <https://github.com/changgi/pdf-batch-analyzer>

## 1. 배경

2026-06-29 Claude 세션의 요청은 “**1000개 PDF 파일 분석 프로그램 개발**”이었고, 같은 계정의 2026-06-24 세션에는 그 대상이
구체적으로 적혀 있습니다 — *“ocr pdf 파일인데 보안이 중요해. 타자체를 스캔한 거야 표가 많아.”*

그 대화의 결론은 “클라우드 OCR은 데이터가 나가므로 쓰지 말고 PaddleOCR(표)·OCRmyPDF(검색 레이어)·Surya(레이아웃)를
로컬에서 쓰라”는 것이었습니다. 이 저장소는 그 앞단을 맡습니다: **어떤 파일이 OCR 대상인지, 몇 쪽인지, 무엇이 중복인지**
를 먼저 가려내고, OCR 엔진은 검증된 것에 넘깁니다.

원본 프로그램과 대화 산출물은 백업에 남아 있지 않아, 위 목적과 제약(로컬 전용·한국어 스캔본·대량 폴더)으로 새로 만들었습니다.

## 2. 무엇을 하는가

| 기능 | 내용 |
|---|---|
| 페이지·용량 | 쪽수, 파일 크기, PDF 버전, 수정 시각, 합계 |
| 종류 판정 | 쪽당 글자 수로 `전자문서` / `스캔(OCR 필요)` / `암호화` / `미확인` 구분 |
| 중복 | SHA-256으로 같은 내용 묶음, 되찾을 수 있는 용량 계산 |
| 표시(flag) | OCR 필요 · 암호화 · 대용량(≥50MB) · 파일명 주의 · 파일명 NFD · **형식 위장** · 오류 |
| 이름·내용 대조 | **매직바이트**(앞 4KB)로 확장자와 실제 형식을 비교 — `.pdf` 로 위장한 PNG·ZIP·HWPX·HTML·Word 를 열기 전에 잡는다 |
| 보고서 | **HTML**(검색·정렬·필터·인쇄) + **CSV**(엑셀, utf-8-sig) + **JSON** |
| 안전 | 네트워크 미사용, 암호화 PDF는 열지 않음, 파일명 HTML 이스케이프 |
| 무의존 모드 | pypdf 가 없으면 바이트만으로 버전·암호화·쪽수 추정 |

## 3. 설치와 실행

```bash
# 선택(권장): 정확한 쪽수·텍스트 추출
pip install pypdf

# 저장소에서 바로 실행(설치 없이)
python -m pdfbatch selfcheck                 # 샘플 PDF를 만들어 전 과정 확인
python -m pdfbatch scan ./기록물              # → ./기록물/_analysis/pdf-report.html

# 패키지로 설치
pip install -e .            # 또는 pip install -e ".[full]"
pdfbatch scan ./기록물
```

### 옵션

| 옵션 | 설명 |
|---|---|
| `--out DIR` | 보고서 위치(기본 `<폴더>/_analysis`) |
| `--name NAME` | 보고서 파일 이름(기본 `pdf-report`) |
| `--workers N` | 동시에 읽을 파일 수(기본 4) |
| `--no-text` | 텍스트 추출 생략(빠름, 종류 판정은 `본문 미확인`) |
| `--exclude PATTERN` | 제외 패턴, 여러 번 사용 가능 |
| `--quiet` | 진행 표시줄 숨김 |

종료 코드: `0` 정상 · `1` 읽지 못한 파일 있음 · `2` 폴더 없음.

## 4. 동작 방식

0. 파일 앞 4KB를 읽어 **매직바이트로 실제 형식을 먼저 판별**한다(`pdfbatch/magic.py`). 이름이 `.pdf` 인데 내용이 PNG·ZIP·HTML·Word 면 파일을 열지 않고 `형식 위장`으로 표시한다(2026-12-08, `aic`의 `sniff_magic` 이식).
1. 폴더를 훑어 `.pdf`(대소문자 무시)를 모읍니다. 숨김 폴더는 건너뜁니다.
2. 파일마다 SHA-256 → pypdf로 페이지·암호화·메타데이터 → (필요 시) 페이지별 텍스트 추출.
3. 쪽당 글자 수가 `40` 미만이면 **스캔(OCR 필요)** 로 판정합니다(`pdfbatch/analyze.py: SCANNED_TEXT_PER_PAGE`).
4. 해시로 중복을 묶고, 통계·페이지 분포를 만듭니다.
5. HTML 템플릿에 값을 채워 파일 하나로 끝나는 보고서를 씁니다. 데이터는 `<script type="application/json">`에 들어가고
   `<`·`>`를 유니코드로 바꿔 스크립트가 닫히지 않게 합니다.

## 5. 검증 (2026-12-08)

| 항목 | 결과 |
|---|---|
| 단위 테스트 | **28 tests OK** — 분석 6 · 스캔 6 · 보고서 4 · CLI 2 · 매직바이트 10(브라우저 규칙 대조 2 포함) |
| 자체 점검 | 샘플 6개 → 전자문서 3 · 스캔 1 · 암호화 1 · 중복 1 (OK) |
| 형식 위장 | `.pdf` 로 위장한 PNG·HTML·ZIP(docx)·HWPX 4건 → 전부 `형식 위장` 판정, PDF 로 열지 않음 |
| 브라우저 검사 | `scripts/check_sniff_ui.py` — 예시 3건 위장 판정·콘솔 오류 0·390px 넘침 0 |
| 예시 보고서 | `docs/demo-report.html` — 샘플 5개 · 202쪽 · OCR 필요 178쪽 |
| UI Craft (core 6 + extended 9) | 랜딩 **100.0 A+**, 보고서 **100.0 A+** |
| 실브라우저 1920×1080 / 390×844 | 콘솔 오류 0 · 가로 넘침 0 |
| 보안 | 악성 파일명 이스케이프 테스트, 비밀키 스캔 0건 |

## 6. 구조

```
pdfbatch/
  analyze.py    한 파일 분석 (pypdf 우선, 없으면 바이트 모드)
  magic.py      매직바이트 형식 판별 (aic sniff_magic 이식, 의존성 0)
  scan.py       폴더 스캔·중복·통계·히스토그램
  report.py     HTML·CSV·JSON 보고서 (HTML은 자체 포함)
  fixtures.py   테스트·데모용 샘플 PDF 생성
  cli.py        명령줄 (scan / selfcheck)
tests/          28개 테스트(test_magic.py 포함)
docs/           랜딩 페이지(+브라우저 형식 검사) + 예시 보고서 + magic-sniff.js + og.png
samples/demo/   예시 보고서를 만든 5개 샘플 PDF
scripts/gate.sh           테스트 → 자체 점검 → 보고서 계약 → 비밀키 → (선택) UI 100점
scripts/check_sniff_ui.py 브라우저 형식 검사 실동작 확인(Playwright)
scripts/make_og.py        공유 카드(1200×630) 생성
skills/pdf-batch-analyzer/SKILL.md  다시 손볼 때의 절차
```

## 7. 한계

- **OCR을 하지 않습니다.** 텍스트 레이어의 글자 수만 셉니다. 스캔본은 OCR 전까지 0에 가깝습니다.
- **표 구조를 읽지 않습니다.** 표 추출이 필요하면 PaddleOCR PP-Structure 등으로 넘기세요.
- **이미지·첨부 개수는 세지 않습니다**(속도).
- **암호가 걸린 PDF는 열지 않습니다.** “암호화”로 표시합니다.
- 간이(무의존) 모드에서는 객체 스트림으로 압축된 PDF의 쪽수를 정확히 셀 수 없습니다.
- 형식 판별은 **앞 4KB** 만 봅니다. 아주 드문 형식(예: 일부 팩스 TIFF 변종)은 "판별 불가"로 남고, 그때는 예전처럼 PDF 로 열어 봅니다.

## 8. 라이선스

MIT. 테스트·데모용 샘플 PDF 생성에 reportlab(BSD)을 선택적으로 사용하며, 실행 시에는 pypdf(BSD)만 선택 의존성입니다.

<!-- handoff:start -->
## 이어서 분석 — 제품군 연계 (`hub-nav` · `?q=` · `?inspect=`)

이 사이트는 `hub/hub-nav.js`(제품군 **G2**)를 쓰고, 아래 형제 도구로 맥락을 넘긴다.
형식 위장 검사 → 무결성 검사·처리방침 대조.

| 도구 | 주소 | 넘기는 값 |
|---|---|---|
| aic | https://aic.archives.ai.kr/ | `?q=<파일명>` |
| privacy-policy-redline | https://changgi.github.io/privacy-policy-redline/?inspect=demo | `?inspect=demo` |

받는 쪽 규칙은 같다 — `?q=<문구>`는 120자로 자르고 제어문자를 지운 뒤 화면에는 `textContent`로만 넣는다.
검색·필터가 있는 도구는 그 문구로 바로 좁히고, 없으면 「이어받은 질의」로만 남긴다.
`?inspect=<값>`은 그 도구의 특정 구역·샘플·실험실을 바로 연다.
<!-- handoff:end -->
