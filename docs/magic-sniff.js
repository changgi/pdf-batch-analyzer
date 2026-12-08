/* magic-sniff.js — 브라우저에서 파일 앞부분만 보고 형식을 판별한다.
 *
 * pdfbatch/magic.py 의 거울 구현이다(같은 표·같은 순서·같은 한글 이름).
 * 파일은 읽기만 하고 어디로도 보내지 않는다(FileReader → ArrayBuffer 4KB).
 *
 * 왜 필요한가: 이름이 .pdf 인 파일을 PDF 로 열기 전에, 내용이 PNG·ZIP·HTML 인지
 * 먼저 확인해야 한다. 확장자만 바꾼 파일은 "읽지 못한 PDF"로 조용히 넘어가고
 * 그 실패가 나중에 OCR 비용·보존기간 산정에서 티가 난다.
 *
 * 사용
 *   PdfMagic.sniffBytes(new Uint8Array(arrayBuffer))
 *     → {label:"png", name:"PNG 이미지", mime:"image/png", group:"image", note:""} | null
 */
(function (root) {
  "use strict";

  var HEAD_BYTES = 4096;

  // [시그니처(바이트 배열), 라벨, MIME, 그룹, 확장자들]
  var SIGNATURES = [
    [[0x25, 0x50, 0x44, 0x46, 0x2d], "pdf", "application/pdf", "document", ["pdf"]],           // %PDF-
    [[0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a], "png", "image/png", "image", ["png"]],
    [[0xff, 0xd8, 0xff], "jpeg", "image/jpeg", "image", ["jpg", "jpeg"]],
    [[0x47, 0x49, 0x46, 0x38, 0x37, 0x61], "gif", "image/gif", "image", ["gif"]],             // GIF87a
    [[0x47, 0x49, 0x46, 0x38, 0x39, 0x61], "gif", "image/gif", "image", ["gif"]],             // GIF89a
    [[0x42, 0x4d], "bmp", "image/bmp", "image", ["bmp"]],                                      // BM
    [[0x49, 0x49, 0x2a, 0x00], "tiff", "image/tiff", "image", ["tif", "tiff"]],
    [[0x4d, 0x4d, 0x00, 0x2a], "tiff", "image/tiff", "image", ["tif", "tiff"]],
    [[0x52, 0x49, 0x46, 0x46], "riff", "application/octet-stream", "media", ["wav", "avi", "webp"]],
    [[0x1a, 0x45, 0xdf, 0xa3], "matroska", "video/x-matroska", "media", ["mkv", "webm"]],
    [[0x4f, 0x67, 0x67, 0x53], "ogg", "audio/ogg", "media", ["ogg", "opus"]],                 // OggS
    [[0x49, 0x44, 0x33], "mp3", "audio/mpeg", "media", ["mp3"]],                               // ID3
    [[0x66, 0x4c, 0x61, 0x43], "flac", "audio/flac", "media", ["flac"]],                       // fLaC
    [[0x50, 0x4b, 0x03, 0x04], "zip", "application/zip", "archive",
      ["zip", "docx", "xlsx", "pptx", "hwpx", "odt", "epub"]],
    [[0x50, 0x4b, 0x05, 0x06], "zip", "application/zip", "archive", ["zip"]],
    [[0xd0, 0xcf, 0x11, 0xe0, 0xa1, 0xb1, 0x1a, 0xe1], "ole", "application/x-ole-storage", "document",
      ["doc", "xls", "ppt", "hwp"]],
    [[0x37, 0x7a, 0xbc, 0xaf, 0x27, 0x1c], "7z", "application/x-7z-compressed", "archive", ["7z"]],
    [[0x52, 0x61, 0x72, 0x21, 0x1a, 0x07], "rar", "application/vnd.rar", "archive", ["rar"]],
    [[0x1f, 0x8b], "gzip", "application/gzip", "archive", ["gz", "tgz"]],
    [[0x00, 0x00, 0x00], "mp4", "video/mp4", "media", ["mp4", "m4a", "m4v", "mov"]]
  ];

  // ZIP 컨테이너 안쪽 이름(ASCII)으로 세부 형식을 가른다.
  var ZIP_MARKERS = [
    ["word/", "docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "document"],
    ["xl/", "xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "document"],
    ["ppt/", "pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", "document"],
    ["version.xml", "hwpx", "application/hwp+zip", "document"],
    ["mimetypeapplication/epub", "epub", "application/epub+zip", "document"]
  ];

  var TEXT_SIGNATURES = [
    ["<!doctype html", "HTML", "text/html", "text", ["html", "htm"]],
    ["<html", "HTML", "text/html", "text", ["html", "htm"]],
    ["<?xml", "XML", "text/xml", "text", ["xml", "svg", "xhtml"]],
    ["{", "JSON", "application/json", "text", ["json"]],
    ["[", "JSON", "application/json", "text", ["json"]]
  ];

  var KOREAN = {
    pdf: "PDF", png: "PNG 이미지", jpeg: "JPEG 이미지", gif: "GIF 이미지", bmp: "BMP 이미지",
    tiff: "TIFF 이미지", riff: "RIFF 미디어", matroska: "MKV/WebM 영상", ogg: "OGG 오디오",
    mp3: "MP3 오디오", flac: "FLAC 오디오", mp4: "MP4 영상", zip: "ZIP 압축",
    ole: "구형 오피스 문서(DOC/XLS/PPT/HWP)", "7z": "7Z 압축", rar: "RAR 압축", gzip: "GZIP 압축",
    docx: "Word 문서", xlsx: "Excel 문서", pptx: "PowerPoint 문서", hwpx: "한글 문서(HWPX)",
    epub: "EPUB 전자책", HTML: "HTML 웹 페이지", XML: "XML 문서", JSON: "JSON 데이터", txt: "텍스트"
  };

  function startsWithAt(bytes, signature, at) {
    if (bytes.length < at + signature.length) return false;
    for (var i = 0; i < signature.length; i++) {
      if (bytes[at + i] !== signature[i]) return false;
    }
    return true;
  }

  // 앞의 BOM·공백·줄바꿈을 건너뛴 위치(최대 16바이트까지만 본다 — 파이썬 lstrip 과 같은 범위)
  function textStart(bytes) {
    var i = 0;
    while (i < bytes.length && i < 16) {
      var b = bytes[i];
      if (b === 0xef && bytes[i + 1] === 0xbb && bytes[i + 2] === 0xbf) { i += 3; continue; }
      if (b === 0x20 || b === 0x09 || b === 0x0d || b === 0x0a) { i += 1; continue; }
      break;
    }
    return i;
  }

  function asciiAt(bytes, at, token) {
    if (bytes.length < at + token.length) return false;
    for (var i = 0; i < token.length; i++) {
      var code = token.charCodeAt(i);
      var b = bytes[at + i];
      if (b >= 0x41 && b <= 0x5a) b += 0x20;  // 대문자 → 소문자
      if (b !== code) return false;
    }
    return true;
  }

  function asciiContains(bytes, token) {
    // 파이썬 쪽은 head.lower().replace(b" ", b"") 로 공백을 지우고 찾는다 — 같은 규칙.
    for (var i = 0; i + token.length <= bytes.length; i++) {
      var matched = true;
      var pos = i;
      for (var t = 0; t < token.length && matched; t++) {
        while (pos < bytes.length && bytes[pos] === 0x20) pos++;
        var b = bytes[pos];
        if (b === undefined) { matched = false; break; }
        if (b >= 0x41 && b <= 0x5a) b += 0x20;
        if (b !== token.charCodeAt(t)) matched = false;
        pos++;
      }
      if (matched) return true;
    }
    return false;
  }

  function sniffBytes(input) {
    var bytes = input instanceof Uint8Array ? input : new Uint8Array(input || []);
    if (!bytes.length) return null;

    var start = textStart(bytes);
    for (var t = 0; t < TEXT_SIGNATURES.length; t++) {
      var sig = TEXT_SIGNATURES[t];
      if (asciiAt(bytes, start, sig[0])) {
        return { label: sig[1], name: KOREAN[sig[1]] || sig[1], mime: sig[2],
                 group: sig[3], extensions: sig[4].slice(), note: "" };
      }
    }

    for (var s = 0; s < SIGNATURES.length; s++) {
      var row = SIGNATURES[s];
      if (!startsWithAt(bytes, row[0], 0)) continue;
      if (row[1] === "zip") {
        for (var m = 0; m < ZIP_MARKERS.length; m++) {
          var mk = ZIP_MARKERS[m];
          if (asciiContains(bytes, mk[0])) {
            return { label: mk[1], name: KOREAN[mk[1]] || mk[1], mime: mk[2], group: mk[3],
                     extensions: row[4].concat([mk[1]]), note: "ZIP 컨테이너 안쪽 구조로 판별" };
          }
        }
      }
      return { label: row[1], name: KOREAN[row[1]] || row[1], mime: row[2], group: row[3],
               extensions: row[4].slice(), note: "" };
    }

    // 메일 게이트웨이 등이 앞에 바이트를 붙인 PDF (앞 1KB 안에 %PDF-)
    for (var i = 0; i < Math.min(bytes.length, 1024); i++) {
      if (startsWithAt(bytes, [0x25, 0x50, 0x44, 0x46, 0x2d], i)) {
        return { label: "pdf", name: KOREAN.pdf, mime: "application/pdf", group: "document",
                 extensions: ["pdf"], note: "PDF 시그니처가 파일 첫 바이트가 아님(앞부분 부가 바이트)" };
      }
    }
    return null;
  }

  function looksLikePdf(detected) {
    if (!detected) return null;
    return String(detected.label).toLowerCase() === "pdf";
  }

  function describeMismatch(fileName, detected) {
    var dot = fileName.lastIndexOf(".");
    var suffix = dot >= 0 ? fileName.slice(dot).toLowerCase() : "(확장자 없음)";
    return "이름은 " + suffix + " 이지만 내용은 " + (detected.name || detected.label) + "입니다";
  }

  var API = {
    HEAD_BYTES: HEAD_BYTES,
    SIGNATURES: SIGNATURES,
    ZIP_MARKERS: ZIP_MARKERS,
    TEXT_SIGNATURES: TEXT_SIGNATURES,
    KOREAN: KOREAN,
    sniffBytes: sniffBytes,
    looksLikePdf: looksLikePdf,
    describeMismatch: describeMismatch
  };
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  else root.PdfMagic = API;
})(typeof window !== "undefined" ? window : globalThis);
