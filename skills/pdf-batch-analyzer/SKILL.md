---
name: pdf-batch-analyze
description: "PDF 폴더를 한 번에 점검할 때 쓰는 절차 — 페이지·전자문서/스캔 구분·OCR 필요 쪽수·중복·낭비 용량을 로컬에서 분석하고 HTML·CSV·JSON 보고서를 만든다. 대량 스캔 기록물의 OCR 대상을 가리거나, 납품 전 PDF 묶음을 점검할 때 읽는다."
---

# PDF 일괄 분석 스킬

## 언제 쓰나

- 폴더(수백~수천 개)의 PDF 중 **어떤 것을 OCR에 넘겨야 하는지** 가려낼 때
- 납품·이관 전에 **중복·낭비 용량·깨진 파일**을 점검할 때
- 페이지 수·용량 합계를 엑셀로 보고해야 할 때(CSV가 바로 열린다)

## 지키는 것

1. **파일을 외부로 보내지 않는다.** 이 도구는 네트워크를 쓰지 않는다. OCR도 클라우드 API가 아니라 로컬 엔진(PaddleOCR·OCRmyPDF)으로 넘긴다.
2. **글자 수만으로 판정한다는 점을 결과에 함께 적는다.** 스캔본에 텍스트 레이어가 얇게 깔린 경우(쪽당 40자 미만)는 OCR 필요로 잡힌다. 이 기준은 `pdfbatch/analyze.py`의 `SCANNED_TEXT_PER_PAGE` 하나로 바꾼다.
3. **암호가 걸린 파일은 열지 않는다.** “암호화”로 표시하고 넘어가며, 오류로 세지 않는다.
4. **보고서에 들어가는 모든 이름은 이스케이프한다.** 악성 파일명 테스트가 `tests/`에 있다.
5. **이름을 믿지 않는다.** 파일을 열기 전에 앞 4KB의 매직바이트로 실제 형식을 본다. `.pdf` 로 위장한 PNG·ZIP·HTML 은 `형식 위장`으로 잡고 열지 않는다 — 위장 파일을 "읽지 못한 PDF"로 넘기면 나중에 OCR 비용·보존기간 산정이 틀린다.

## 절차

### 1) 한 번 돌려 보기

```bash
python -m pdfbatch selfcheck          # 샘플 PDF를 만들어 전 과정 확인(설치 확인)
python -m pdfbatch scan ./기록물       # → ./기록물/_analysis/pdf-report.html
```

### 2) 큰 묶음 다루기

```bash
# 1,000개 이상: 워커를 늘리고, 텍스트 추출은 필요할 때만
python -m pdfbatch scan /data/기록물 --workers 8 --out /data/_분석 --name 2026-상반기

# 개인정보 폴더·임시 파일 제외
python -m pdfbatch scan . --exclude '*/개인/*' --exclude '*_tmp*'

# 쪽수·중복만 볼 때(가장 빠름)
python -m pdfbatch scan . --no-text
```

### 3) 결과 읽기

- `pdf-report.html` — 검색·정렬·필터. “OCR 필요”와 “암호화”로 걸러 먼저 처리한다.
- `형식 위장` — 이름만 `.pdf` 인 다른 형식(Content는 `detected_format` 열). 원본을 다시 받거나 확장자를 바로잡은 뒤 다시 돌린다. 이 파일들은 페이지·텍스트 집계에서 빠지므로, 총 페이지 수가 줄었다면 이 항목을 먼저 본다.
- `pdf-report.csv` — 엑셀(utf-8-sig). 파일 목록을 담당자에게 넘길 때.
- `pdf-report.json` — 다른 스크립트·MCP 도구에 연결할 때.
- 종료 코드: `0` 정상, `1` 읽지 못한 파일 있음, `2` 폴더 없음 — 배치 스크립트에서 분기에 쓴다.

### 4) OCR로 넘기기 (도구 밖)

```bash
# 검색 가능한 PDF 만들기(텍스트 레이어 삽입)
ocrmypdf --language kor+eng --skip-text 입력.pdf 출력.pdf

# 표 구조까지 필요하면 PaddleOCR PP-Structure(로컬, GPU 권장)
```

이 저장소는 “무엇을 넘길지”까지 책임지고, OCR 자체는 검증된 엔진에 맡긴다.

## 함정

- **pypdf 가 없으면 간이 모드**로 떨어진다. 쪽수는 세지만 텍스트는 못 읽어 “본문 미확인”이 늘어난다. `pip install pypdf`.
- **객체 스트림으로 압축된 PDF**는 간이 모드에서 쪽수를 0으로 본다. 이때는 pypdf 설치가 필수다.
- **한글 파일명 NFD**(macOS에서 만든 파일)는 검색·정렬이 어긋난다. `파일명 NFD` 표시가 뜨면 NFC로 정규화해 두는 편이 좋다.
- 보고서 HTML은 파일명을 이스케이프하므로, 이름에 `<`·`&`가 있어도 표는 깨지지 않는다. 다만 파일 시스템에서 쓰지 말아야 할 문자(`: * ? " < > |`)는 애초에 만들지 않는 게 맞다.

## 검증

```bash
bash scripts/gate.sh
UI_CRAFT=/path/to/ui-craft-harness bash scripts/gate.sh   # UI 100점까지
python3 scripts/check_sniff_ui.py                         # 브라우저 형식 검사 실동작(Playwright)
python3 -m pytest tests/test_magic.py                     # 매직바이트 + 브라우저 규칙 대조
```
