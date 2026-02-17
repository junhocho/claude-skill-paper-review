# Paper Review Skill for Claude Code

A Claude Code skill for reviewing academic papers in an Obsidian vault.

## Features

- Finds papers by name or citekey
- Reads PDFs directly from local storage
- Generates structured reviews following a consistent template
- Validates review format with included Python script
- Handles large PDFs (32MB+) by requesting page ranges

## Prerequisites

- [Obsidian](https://obsidian.md/) vault
- PDF files accessible via local file path
- `zotero_annotations/` folder with paper metadata (containing `pdf-path` in frontmatter)
- `qpdf` (optional, for extracting pages from large PDFs)

### Optional: Zotero Integration

This skill reads from `zotero_annotations/` folder, which can be populated by:
- [Zotero Integration](https://github.com/mgmeyers/obsidian-zotero-integration) Obsidian plugin
- Or any other method that creates markdown files with `pdf-path` in frontmatter

**Note:** Zotero does not need to be running for this skill to work. It only reads existing files.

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

## File Structure

```
paper-review/
├── skill.md              # Main skill definition
├── references/
│   └── review-template.md    # Review format guide
├── scripts/
│   └── validate_review.py    # Format validation script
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
