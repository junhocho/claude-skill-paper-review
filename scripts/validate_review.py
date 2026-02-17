#!/usr/bin/env python3
"""
Paper Review Format Validator

Validates that a paper review markdown file contains all required sections.
"""

import re
import sys
from pathlib import Path


def validate_review(filepath: str) -> dict:
    """
    Validate a paper review markdown file.

    Returns:
        dict with 'valid' (bool), 'missing' (list), 'warnings' (list)
    """
    path = Path(filepath)
    if not path.exists():
        return {"valid": False, "missing": ["File not found"], "warnings": []}

    content = path.read_text(encoding="utf-8")

    missing = []
    warnings = []

    # 1. Check ![[citekey]] embed (첫 번째 줄 또는 상단에)
    # citekey: 알파벳으로 시작, 알파벳/숫자 조합 (연도 optional)
    # 예: huangTest2025, AppleIntelligenceFoundation, kareerEmergenceHumanRobot
    if not re.search(r'!\[\[[a-zA-Z][a-zA-Z0-9]+\]\]', content):
        missing.append("![[citekey]] embed (예: ![[huangSpatiallyAnchoredTactile2025]])")

    # 2. Check ![[*.pdf]] embed
    if not re.search(r'!\[\[.+\.pdf\]\]', content, re.IGNORECASE):
        missing.append("![[*.pdf]] embed (예: ![[Author 등 - 2025 - Title.pdf]])")

    # 3. Check metadata fields
    metadata_fields = {
        "저자": r'\*\*저자\*\*\s*:',
        "소속": r'\*\*소속\*\*\s*:',
        "arXiv": r'\*\*arXiv\*\*\s*:'
    }

    for field, pattern in metadata_fields.items():
        if not re.search(pattern, content):
            missing.append(f"**{field}**: 메타데이터")

    # 4. Check main review section
    if not re.search(r'^##\s*논문\s*리뷰', content, re.MULTILINE):
        missing.append("## 논문 리뷰 섹션")

    # 5. Check subsections 1-6
    required_sections = {
        "1": "핵심 기여 요약",
        "2": "전반적인 연구 오버뷰",
        "3": "연구의 실제 활용 가능성",
        "4": "저자의 배경 및 영향력",
        "5": "후속 연구 및 산업 발전",
        "6": "논문에 대한 비판적 사고"
    }

    for num, desc in required_sections.items():
        # 다양한 형식 허용: ### 1., ### 1. 제목, ### 1 제목 등
        pattern = rf'^###\s*{num}\.?\s*'
        if not re.search(pattern, content, re.MULTILINE):
            missing.append(f"### {num}. {desc}")

    # 6. Check summary section
    if not re.search(r'^##\s*(요약|갈무리)', content, re.MULTILINE):
        missing.append("## 요약 (갈무리) 섹션")

    # Warnings (non-critical)
    # Check if horizontal rule exists after metadata
    if not re.search(r'^---\s*$', content, re.MULTILINE):
        warnings.append("구분선 (---) 없음")

    # Check if table exists in section 2
    if re.search(r'^###\s*2\.', content, re.MULTILINE):
        if not re.search(r'\|.+\|', content):
            warnings.append("섹션 2에 테이블 없음 (권장)")

    return {
        "valid": len(missing) == 0,
        "missing": missing,
        "warnings": warnings
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_review.py <review_file.md>")
        sys.exit(1)

    filepath = sys.argv[1]
    result = validate_review(filepath)

    if result["valid"]:
        print("✅ 리뷰 포맷 검증 통과!")
        if result["warnings"]:
            print("\n⚠️ 경고 (선택적 개선):")
            for w in result["warnings"]:
                print(f"  - {w}")
        sys.exit(0)
    else:
        print("❌ 리뷰 포맷 검증 실패\n")
        print("누락된 항목:")
        for m in result["missing"]:
            print(f"  - {m}")
        if result["warnings"]:
            print("\n⚠️ 경고:")
            for w in result["warnings"]:
                print(f"  - {w}")
        sys.exit(1)


if __name__ == "__main__":
    main()
