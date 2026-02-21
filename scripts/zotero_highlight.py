#!/usr/bin/env python3
"""
PDF에서 인용 문장의 좌표를 찾아 Zotero 하이라이트 annotation을 생성하는 범용 CLI 도구.

사용법:
  # 자동 모드 (JS Bridge 플러그인 필요)
  python3 zotero_highlight.py --pdf-path paper.pdf --item-key ABC123 --quotes-json quotes.json --token my-token

  # 클립보드 모드 (수동 붙여넣기)
  python3 zotero_highlight.py --pdf-path paper.pdf --item-key ABC123 --quotes-json quotes.json --clipboard

  # 파일 출력 모드
  python3 zotero_highlight.py --pdf-path paper.pdf --item-key ABC123 --quotes-json quotes.json --output highlight.js

quotes JSON 포맷:
  [{"text": "검색 문장", "page": 3, "color": "#ffd400", "comment": "메모"}, ...]
"""

import argparse
import json
import subprocess
import sys
import urllib.request
import urllib.error

try:
    import fitz  # PyMuPDF
except ImportError:
    print("ERROR: PyMuPDF가 필요합니다. 설치: pip install PyMuPDF", file=sys.stderr)
    sys.exit(1)

# Zotero 기본 색상 팔레트
COLORS = {
    "yellow": "#ffd400",
    "green": "#5fb236",
    "blue": "#2ea8e5",
    "red": "#ff6666",
    "purple": "#a28ae5",
}

ZOTERO_URL = "http://127.0.0.1:23119"


def make_sort_index(page_index, y_pos):
    """Zotero sortIndex 생성: PPPPP|YYYYYY|NNNNN"""
    return f"{page_index:05d}|{int(y_pos):06d}|00000"


def escape_js(s):
    """JS 문자열 이스케이프"""
    return s.replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\n', ' ')


def find_quote_rects(doc, text, page_num):
    """PDF에서 텍스트 좌표를 찾아 Zotero annotation용 rect 리스트 반환."""
    page = doc[page_num - 1]
    page_height = page.rect.height

    instances = page.search_for(text)

    # 전체 텍스트로 못 찾으면 앞부분 50자로 재시도
    if not instances and len(text) > 50:
        instances = page.search_for(text[:50])

    if not instances:
        return None, None

    # PyMuPDF 좌표 → PDF 좌표 (y축 반전)
    rects = []
    min_y_pdf = float('inf')
    for r in instances:
        pdf_rect = [
            round(r.x0, 2),
            round(page_height - r.y1, 2),
            round(r.x1, 2),
            round(page_height - r.y0, 2),
        ]
        rects.append(pdf_rect)
        min_y_pdf = min(min_y_pdf, pdf_rect[1])

    return rects, min_y_pdf


def generate_js(item_key, annotations):
    """Zotero JavaScript 코드 생성."""
    parts = []
    parts.append(f"var item = await Zotero.Items.getByLibraryAndKeyAsync(Zotero.Libraries.userLibraryID, '{item_key}');")
    parts.append("if (!item) { return 'ERROR: item not found'; }")
    parts.append("var count = 0;")
    parts.append("")

    for ann in annotations:
        position = json.dumps({"pageIndex": ann["page_index"], "rects": ann["rects"]})
        sort_index = make_sort_index(ann["page_index"], ann["min_y"])

        parts.append(f"// Page {ann['page']}: {ann['comment']}")
        parts.append("{")
        parts.append(f'  var a = new Zotero.Item("annotation");')
        parts.append(f"  a.libraryID = item.libraryID;")
        parts.append(f"  a.parentID = item.id;")
        parts.append(f'  a.annotationType = "highlight";')
        parts.append(f'  a.annotationText = "{escape_js(ann["text"])}";')
        parts.append(f'  a.annotationColor = "{ann["color"]}";')
        parts.append(f'  a.annotationComment = "{escape_js(ann["comment"])}";')
        parts.append(f'  a.annotationPageLabel = "{ann["page"]}";')
        parts.append(f'  a.annotationSortIndex = "{sort_index}";')
        parts.append(f"  a.annotationPosition = JSON.stringify({position});")
        parts.append(f"  await a.saveTx();")
        parts.append(f"  count++;")
        parts.append("}")
        parts.append("")

    parts.append('return count + " annotations created!";')
    return "\n".join(parts)


def execute_via_bridge(js_code, token):
    """Zotero JS Bridge 플러그인을 통해 JS 코드 실행."""
    url = f"{ZOTERO_URL}/js-bridge/execute"
    req = urllib.request.Request(
        url,
        data=js_code.encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "text/plain",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return True, result
    except urllib.error.URLError as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)


def ping_bridge():
    """JS Bridge 플러그인 상태 확인."""
    try:
        req = urllib.request.Request(f"{ZOTERO_URL}/js-bridge/ping", method="GET")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description="Zotero PDF 하이라이트 도구")
    parser.add_argument("--pdf-path", required=True, help="PDF 파일 경로")
    parser.add_argument("--item-key", required=True, help="Zotero item key (storage 폴더명)")
    parser.add_argument("--quotes-json", required=True, help="인용 문장 JSON 파일 경로")
    parser.add_argument("--token", help="JS Bridge 인증 토큰 (자동 실행 모드)")
    parser.add_argument("--clipboard", action="store_true", help="JS 코드를 클립보드에 복사")
    parser.add_argument("--output", help="JS 코드를 파일로 저장")
    args = parser.parse_args()

    # quotes JSON 로드
    with open(args.quotes_json, "r", encoding="utf-8") as f:
        quotes = json.load(f)

    if not quotes:
        print("ERROR: quotes JSON이 비어있습니다.", file=sys.stderr)
        sys.exit(1)

    # PDF 열기 및 좌표 추출
    doc = fitz.open(args.pdf_path)
    annotations = []
    not_found = []

    for q in quotes:
        text = q["text"]
        page = q["page"]
        color = q.get("color", "#ffd400")
        comment = q.get("comment", "")

        # 색상 이름을 hex로 변환
        if color in COLORS:
            color = COLORS[color]

        rects, min_y = find_quote_rects(doc, text, page)
        if rects is None:
            not_found.append(f"  Page {page}: {text[:60]}...")
            continue

        annotations.append({
            "text": text,
            "page": page,
            "page_index": page - 1,
            "color": color,
            "comment": comment,
            "rects": rects,
            "min_y": min_y,
        })

    doc.close()

    # 결과 출력
    if not_found:
        print(f"WARNING: {len(not_found)}개 문장을 PDF에서 찾지 못했습니다:", file=sys.stderr)
        for msg in not_found:
            print(msg, file=sys.stderr)

    if not annotations:
        print("ERROR: 하이라이트할 문장이 없습니다.", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(annotations)}/{len(quotes)} quotes in PDF", file=sys.stderr)

    # JS 코드 생성
    js_code = generate_js(args.item_key, annotations)

    # 출력 모드 결정
    if args.token:
        # 자동 실행 모드
        ping = ping_bridge()
        if not ping:
            print("WARNING: JS Bridge 플러그인에 연결할 수 없습니다. 클립보드 모드로 fallback.", file=sys.stderr)
            _copy_to_clipboard(js_code)
            return

        ok, result = execute_via_bridge(js_code, args.token)
        if ok:
            print(f"SUCCESS: {result.get('result', 'done')}", file=sys.stderr)
        else:
            print(f"ERROR: 실행 실패 - {result}. 클립보드 모드로 fallback.", file=sys.stderr)
            _copy_to_clipboard(js_code)
    elif args.clipboard:
        _copy_to_clipboard(js_code)
    elif args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(js_code)
        print(f"JS 코드 저장: {args.output}", file=sys.stderr)
    else:
        # 기본: stdout 출력
        print(js_code)


def _copy_to_clipboard(js_code):
    """pbcopy로 클립보드에 복사 (macOS)."""
    try:
        proc = subprocess.run(["pbcopy"], input=js_code.encode("utf-8"), check=True)
        print("JS 코드가 클립보드에 복사되었습니다.", file=sys.stderr)
        print("Zotero > Tools > Developer > Run JavaScript에 붙여넣고 실행하세요.", file=sys.stderr)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("ERROR: 클립보드 복사 실패. --output 옵션을 사용하세요.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
