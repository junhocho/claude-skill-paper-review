---
name: paper-review
description: This skill should be used when reviewing academic papers in the Obsidian vault. Use this skill when the user asks to review a paper (e.g., "@Attention 리뷰 해줘", "논문 리뷰해줘"), wants to read and summarize a paper linked via Zotero annotations, or needs a critical analysis following a structured review template. The skill finds the paper's PDF from Zotero storage, reads it, and writes the review in the user's note file (NOT in zotero_annotations). **IMPORTANT: 32MB 이상의 PDF는 사전에 사용자에게 페이지 범위를 확인합니다.**
---

# Paper Review

## Overview

1. 노트 파일 찾기/생성
2. Zotero citekey 추출
3. PDF 찾아서 읽기
4. 리뷰 작성 → `references/review-template.md` 참고
5. 노트 파일에 리뷰 추가
6. **포맷 검증** → `scripts/validate_review.py` 실행

> **⚠️ 절대로 `zotero_annotations/` 폴더 파일 수정 금지!** (Zotero 동기화 시 덮어씀)

---

## Workflow

### Step 1: Find or Create Note

**Case A: 기존 노트 있음** (e.g., "@Attention 리뷰 해줘")
```bash
find . -iname "*attention*" -name "*.md" | grep -v zotero_annotations
```

**Case B: 새 논문** → `./{논문명}.md` 생성

### Step 2: Extract citekey

노트에서 `![[citekey]]` 확인 → `zotero_annotations/{citekey}.md` 매칭

**citekey 없으면 → Skill(zotero) invoke:**
```bash
python3 .claude/skills/zotero/scripts/zotero_tool.py search --keyword "논문명" --list
python3 .claude/skills/zotero/scripts/zotero_tool.py import -c {citekey}
```

### Step 3: Read Zotero Annotation

`zotero_annotations/{citekey}.md`에서 PDF 경로 추출:
```yaml
pdf-path: "file:///opt/zotero/storage/BEXY9LPV/paper.pdf"
```

### Step 4: Read PDF

**4-1. 파일 크기 확인**
```bash
du -m "{pdf_path}" | cut -f1
```

**4-2. 크기별 처리**

| 크기 | 처리 |
|------|------|
| < 32MB | 바로 Read tool |
| ≥ 32MB | 페이지 범위 요청 → qpdf 추출 → Read tool |

```bash
# 페이지 범위 추출
qpdf "{pdf_path}" --pages . 1-20 -- /tmp/paper_extract.pdf
```

### Step 5: Write Review

**`references/review-template.md` 참고하여 리뷰 작성**

### Step 6: Append to Note

노트 파일의 `---` 이후에 리뷰 추가 (zotero_annotations 아님!)

**필수 포맷** (review-template.md 참고):
```markdown
![[citekey]]
![[Author 등 - Year - Title.pdf]]

**저자**: ...
**소속**: ...
**arXiv**: ...

---

## 논문 리뷰

### 1. 핵심 기여 요약
### 2. 전반적인 연구 오버뷰
### 3. 연구의 실제 활용 가능성 평가
### 4. 저자의 배경 및 영향력 평가
### 5. 후속 연구 및 산업 발전 가능성 평가
### 6. 논문에 대한 비판적 사고

---

## 요약 (갈무리)
```

### Step 7: Validate Format

리뷰 작성 완료 후 **반드시** 검증 스크립트 실행:

```bash
python3 .claude/skills/paper-review/scripts/validate_review.py "{review_file.md}"
```

**검증 실패 시**: 누락된 섹션만 보완 (전체 재작성 불필요)

---

## Error Handling

| 상황 | 대응 |
|------|------|
| PDF ≥ 32MB | "PDF 파일 크기가 {size}MB입니다. 페이지 범위를 지정해주세요. (예: 1-20)" |
| PDF 미발견 | "PDF 파일을 찾을 수 없습니다." |
| 논문 미발견 | "'{query}' 관련 논문을 찾을 수 없습니다." |

---

## Special Commands

| 명령어 | 동작 |
|--------|------|
| "방금 논문 리뷰해줘" | Zotero 최근 논문 import 후 리뷰 |
| "N장까지만 리뷰해줘" | 처음 N페이지만 읽기 |
| "갈무리 해줘" | 5-10개 bullet point 요약 |

---

## Resources

- `references/review-template.md` - 리뷰 형식 및 섹션별 가이드
- `scripts/validate_review.py` - 리뷰 포맷 검증 스크립트

### Zotero Storage

- 경로: `~/Zotero/storage/{ITEMKEY}/`
- `open-pdf` 링크의 item key와 `select` 링크의 item key는 다름
