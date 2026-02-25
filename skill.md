---
name: paper-review
description: This skill should be used when reviewing academic papers in the Obsidian vault. Use this skill when the user asks to review a paper (e.g., "@Attention 리뷰 해줘", "논문 리뷰해줘"), wants to read and summarize a paper linked via Zotero annotations, or needs a critical analysis following a structured review template. The skill finds the paper's PDF from Zotero storage, reads it, and writes the review in the user's note file (NOT in zotero_annotations). **IMPORTANT: 32MB 이상의 PDF는 사전에 사용자에게 페이지 범위를 확인합니다.**
---

# Paper Review

## Overview

1. 노트 파일 찾기/생성
2. Zotero citekey 추출
3. PDF 찾아서 읽기 (PDF 경로 + item-key 확인)
4. 리뷰 작성 + **핵심 인용문 수집** → `references/review-template.md` 참고
5. 노트 파일에 리뷰 추가
6. **Zotero 하이라이트** → 텍스트 인용문 + Figure/Table area annotation
7. **Re-import** → annotation 동기화
8. **포맷 검증** → `scripts/validate_review.py` 실행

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
pdf-path: "file:///opt/zotero/storage/XXXXXXXX/paper.pdf"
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

### Step 5: Write Review & Collect Quotes

**`references/review-template.md` 참고하여 리뷰 작성**

리뷰를 작성하면서 **동시에** 리뷰에서 참조/인용하는 PDF 원문 문장을 수집한다. 이 인용문들은 Step 7에서 Zotero PDF annotation으로 하이라이트된다.

**인용문 수집 규칙:**
- 리뷰 각 섹션에서 근거로 사용한 원문 문장을 **정확한 PDF 텍스트**로 수집
- **LaTeX 수식/특수문자 제외**: `π₀`, `\pi_{uni}`, `R^{5x3}` 등 수식이 포함된 문장은 수식 부분을 제거하고 앞뒤 일반 텍스트만 수집하거나, 수식 없는 다른 문장을 선택
- 15~25개 정도가 적절 (너무 많으면 PDF가 과도하게 하이라이트됨)
- 색상은 내용 성격에 따라 구분:

| 색상 | hex | 용도 | 예시 |
|------|-----|------|------|
| Yellow | `#ffd400` | 핵심 정의/개념, 주요 결과 수치 | "achieves 95% success rate" |
| Green | `#5fb236` | 방법론/아키텍처/알고리즘 설계 | "uses two dedicated MLPs" |
| Blue | `#2ea8e5` | 데이터셋 스펙, 실험 설정, 수치 | "collected 110 traj/hr" |
| Red | `#ff6666` | 한계점/비판적 포인트/실패 사례 | "performance drops to 21%" |
| Purple | `#a28ae5` | motivation, 기타 주목 사항 | "existing approaches suffer..." |

**comment 작성**: 각 quote에 한국어로 간결한 메모를 달아 왜 이 부분이 중요한지 기록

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

### Step 7: Zotero 하이라이트 (필수)

리뷰 작성 시 수집한 인용문으로 Zotero PDF에 annotation을 생성한다. **리뷰의 모든 주장에는 원문 근거가 있어야 하며, 그 근거는 하이라이트로 추적 가능해야 한다.**

하이라이트는 두 종류로 구성:
1. **텍스트 하이라이트** (Step 7-A): 핵심 문장/수치에 대한 텍스트 annotation
2. **Area annotation** (Step 7-B): 주요 Figure/Table에 대한 영역 annotation

**7-0. PDF 경로 및 item-key 확인**

`zotero_annotations/{citekey}.md` frontmatter에서:
- `pdf-path`: PDF 실제 경로 (`file:///` prefix 제거)
- item-key: pdf-path URL의 `/storage/{ITEMKEY}/` 부분

---

#### Step 7-A: 텍스트 하이라이트

Step 5에서 수집한 인용문을 JSON으로 작성:

```json
[
  {"text": "PDF에서 검색 가능한 정확한 원문 텍스트", "page": 3, "color": "#ffd400", "comment": "한국어 메모"},
  ...
]
```

**⚠️ 주의사항:**
- **LaTeX 수식 포함 문장 회피**: `\pi_{uni}`, `R^{5x3}`, `f_t^{tac-f}` 등 수식이 있으면 PDF 텍스트 매칭 실패. 수식이 포함된 문장 대신 **수식 없는 서술 문장**을 선택하거나, 수식 전후의 일반 텍스트 부분만 발췌
- page 번호는 PDF 페이지 번호 (논문 내부 번호 아님)
- 줄바꿈이 있을 수 있으므로 한 문장 이내로 짧게 발췌

```bash
# quotes JSON 저장
cat > /tmp/zotero_quotes_{citekey}.json << 'EOF'
[quotes 내용]
EOF

# 하이라이트 실행
python3 .claude/skills/zotero/scripts/zotero_highlight.py highlight \
  --pdf-path "{pdf_path}" \
  --item-key "{item_key}" \
  --quotes-json /tmp/zotero_quotes_{citekey}.json
```

---

#### Step 7-B: Figure/Table Area Annotation

논문의 **주요 Figure와 Table**에 영역 annotation을 생성한다. 리뷰에서 언급한 핵심 시각자료를 Zotero에서 바로 확인할 수 있게 한다.

**대상 선정 기준** (보통 3~5개):
- Main architecture/pipeline figure (거의 항상 포함)
- 핵심 결과 Table (main result, ablation)
- 리뷰에서 비판적으로 분석한 Figure/Table

**⚠️ 캡션 포함 규칙:** 일부분만 선택적으로 캡처하는 경우가 아니라면, **반드시 Figure/Table의 caption 텍스트까지 포함**하여 bounding box를 설정한다. caption이 잘려나가면 Zotero에서 해당 Figure/Table이 무엇인지 식별하기 어렵다.

**절차:**

1. **render-page로 해당 페이지 렌더링 + 텍스트 블록 좌표 확인:**
```bash
python3 .claude/skills/zotero/scripts/zotero_highlight.py render-page \
  --pdf-path "{pdf_path}" --page {N} --blocks 2>/tmp/blocks_p{N}.txt
```

2. **렌더링 이미지를 Read tool로 확인** + blocks 좌표를 참고하여 bounding box 결정:
- **blocks 출력에서 "Fig. N:" 또는 "Table N:" 캡션 텍스트의 y 좌표 하단**을 bounding box의 y2 값으로 사용
- Figure 상단은 figure 본체의 시작점, 하단은 caption 텍스트의 끝점을 포함
- 텍스트 블록 좌표(stderr)에서 caption/header 위치를 정확히 파악

3. **area annotation 생성:**
```bash
python3 .claude/skills/zotero/scripts/zotero_highlight.py area \
  --pdf-path "{pdf_path}" --item-key "{item_key}" \
  --page {N} --rect {x1} {y1} {x2} {y2} --padding 3 \
  --color {color} --comment "Figure/Table N: 설명"
```

**area annotation 색상 가이드:**

| 대상 | 색상 | 용도 |
|------|------|------|
| Architecture diagram | green | 메인 아키텍처/파이프라인 |
| Result table (main) | yellow | 핵심 성능 결과 |
| Ablation table | red | 비판적 분석 대상 ablation |
| Data/spec table | blue | 데이터셋/실험 설정 |

**여러 페이지의 Figure/Table을 처리할 때**: render-page와 area 명령을 각각 병렬 실행하여 효율화

### Step 8: Re-import

하이라이트 생성 후 **반드시** re-import하여 Obsidian에 annotation 동기화:

```bash
python3 .claude/skills/zotero/scripts/zotero_tool.py import -c {citekey}
```

### Step 9: Validate Format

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
| "방금 논문 리뷰해줘" | Zotero 최근 논문 import 후 리뷰 + 하이라이트 |
| "N장까지만 리뷰해줘" | 처음 N페이지만 읽기 |
| "갈무리 해줘" | 5-10개 bullet point 요약 |
| "하이라이트 없이 리뷰해줘" | 하이라이트 Step 7-8 생략 |

---

## Resources

- `references/review-template.md` - 리뷰 형식 및 섹션별 가이드
- `scripts/validate_review.py` - 리뷰 포맷 검증 스크립트

### Zotero Storage

- 경로: `~/Zotero/storage/{ITEMKEY}/`
- `open-pdf` 링크의 item key와 `select` 링크의 item key는 다름
