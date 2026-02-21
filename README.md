# Paper Review Skill for Claude Code

A Claude Code skill for reviewing academic papers in an Obsidian vault.

## Features

- Finds papers by name or citekey
- Reads PDFs directly from local storage
- Generates structured reviews following a consistent template
- Validates review format with included Python script
- Handles large PDFs (32MB+) by requesting page ranges
- **Zotero PDF 하이라이트**: 리뷰에서 인용한 핵심 문장을 Zotero PDF에 자동 하이라이트

## Prerequisites

- [Obsidian](https://obsidian.md/) vault
- PDF files accessible via local file path
- `zotero_annotations/` folder with paper metadata (containing `pdf-path` in frontmatter)
- `qpdf` (optional, for extracting pages from large PDFs)
- [PyMuPDF](https://pymupdf.readthedocs.io/) (optional, for Zotero highlight feature): `pip install PyMuPDF`

### Optional: Zotero Integration

This skill reads from `zotero_annotations/` folder, which can be populated by:
- [Zotero Integration](https://github.com/mgmeyers/obsidian-zotero-integration) Obsidian plugin
- Or any other method that creates markdown files with `pdf-path` in frontmatter

**Note:** Zotero does not need to be running for this skill to work. It only reads existing files.

### Optional: Zotero JS Bridge Plugin (자동 하이라이트용)

리뷰 후 "하이라이트 해줘" 명령으로 Zotero PDF에 자동 하이라이트를 생성하려면 JS Bridge 플러그인이 필요합니다.

**설치 방법:**

1. 플러그인 빌드:
   ```bash
   cd .claude/skills/paper-review/zotero-js-bridge
   zip -r js-bridge.xpi manifest.json bootstrap.js
   ```

2. Zotero에 설치:
   - Zotero > Tools > Plugins > Install Plugin from File
   - `js-bridge.xpi` 선택

3. 인증 토큰 설정:
   - Zotero > Settings > Advanced > Config Editor
   - `extensions.zotero.js-bridge.token` 검색 (없으면 새로 생성)
   - 원하는 토큰 값 설정 (예: `my-secret-token`)

4. 확인:
   ```bash
   curl http://127.0.0.1:23119/js-bridge/ping
   ```

**플러그인 없이도 사용 가능**: `--clipboard` 모드로 JS 코드를 클립보드에 복사 후 Zotero JS Console에서 수동 실행할 수 있습니다.

## Installation

1. Copy the `paper-review` folder to `.claude/skills/` in your Obsidian vault
2. Ensure you have paper metadata files in `zotero_annotations/` folder with `pdf-path` frontmatter

## Usage

Trigger the skill by asking Claude Code to review a paper:

```
@Attention 리뷰 해줘
Review the paper on VLA
논문 리뷰해줘
```

### Special Commands

| Command | Description |
| --- | --- |
| "방금 논문 리뷰해줘" | Review the most recently added paper (requires zotero skill) |
| "N장까지만 리뷰해줘" | Read only the first N pages |
| "갈무리 해줘" | Generate 5-10 bullet point summary |
| "하이라이트 해줘" | 리뷰에서 인용한 문장을 Zotero PDF에 하이라이트 |

## File Structure

```
paper-review/
├── skill.md                  # Main skill definition
├── references/
│   └── review-template.md    # Review format guide
├── scripts/
│   ├── validate_review.py    # Format validation script
│   └── zotero_highlight.py   # Zotero PDF highlight tool
├── zotero-js-bridge/
│   ├── manifest.json         # Zotero plugin metadata
│   └── bootstrap.js          # HTTP endpoint registration
└── README.md
```

## Review Template

Reviews follow a structured format with 6 sections:

1. Core Contribution Summary
2. Research Overview (table format)
3. Practical Applicability
4. Author Background & Influence
5. Future Research & Industry Impact
6. Critical Analysis

See `references/review-template.md` for detailed guidelines.

## Zotero Highlight

리뷰/Q&A에서 인용한 핵심 문장을 Zotero PDF에 하이라이트 annotation으로 생성합니다.

### 색상 팔레트

| 색상 | hex | 용도 |
|------|-----|------|
| Yellow | `#ffd400` | 핵심 정의/개념 |
| Green | `#5fb236` | 방법론/아키텍처 |
| Blue | `#2ea8e5` | 데이터셋/스펙 |
| Red | `#ff6666` | 한계/비판적 포인트 |
| Purple | `#a28ae5` | 기타 주목할 사항 |

### CLI 사용법

```bash
# 자동 실행 (JS Bridge 플러그인 필요)
python3 .claude/skills/paper-review/scripts/zotero_highlight.py \
  --pdf-path "/path/to/paper.pdf" \
  --item-key "ABC123" \
  --quotes-json quotes.json \
  --token "my-token"

# 클립보드에 복사 (수동 모드)
python3 .claude/skills/paper-review/scripts/zotero_highlight.py \
  --pdf-path "/path/to/paper.pdf" \
  --item-key "ABC123" \
  --quotes-json quotes.json \
  --clipboard
```

## Validation

After writing a review, validate the format:

```bash
python3 .claude/skills/paper-review/scripts/validate_review.py "path/to/review.md"
```

## Important Notes

- **Never modify files in `zotero_annotations/`** - they may be overwritten by sync tools
- Reviews should be written in separate note files, not in annotation files
- For paper discovery/import, use the separate `zotero` skill

## License

MIT
