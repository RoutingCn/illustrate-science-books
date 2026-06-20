#!/usr/bin/env python3
import argparse
import json
import re
import sys
from pathlib import Path

CHAPTER_RE = re.compile(
    r"^(?:第[一二三四五六七八九十百千万0-9]+章\b.*|Chapter\s+\d+\b.*)$",
    re.IGNORECASE,
)


def read_text(path: Path) -> tuple[str, list[str]]:
    suffix = path.suffix.lower()
    warnings: list[str] = []
    if suffix in {".txt", ".md", ".markdown"}:
        return path.read_text(encoding="utf-8-sig"), warnings
    if suffix == ".docx":
        from docx import Document

        doc = Document(path)
        return "\n".join(paragraph.text for paragraph in doc.paragraphs), warnings
    if suffix == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(path)
        pages = [(page.extract_text() or "") for page in reader.pages]
        if any(not page.strip() for page in pages):
            warnings.append(
                "One or more PDF pages have no extractable text; "
                "OCR may be required."
            )
        return "\n\n".join(pages), warnings
    raise ValueError(f"unsupported manuscript extension: {suffix}")


def split_chapters(text: str, markdown: bool) -> list[dict]:
    lines = text.splitlines()
    chapters: list[dict] = []
    title = "Untitled"
    body: list[str] = []

    def flush():
        nonlocal body
        content = "\n".join(body).strip()
        if content or chapters:
            chapters.append({
                "id": f"chapter-{len(chapters) + 1:02d}",
                "title": title,
                "text": content,
            })
        body = []

    for raw in lines:
        stripped = raw.strip()
        markdown_title = markdown and stripped.startswith("# ")
        plain_title = bool(CHAPTER_RE.match(stripped))
        if markdown_title or plain_title:
            if body or chapters or title != "Untitled":
                flush()
            title = stripped[2:].strip() if markdown_title else stripped
        else:
            body.append(raw)
    flush()
    return chapters or [{
        "id": "chapter-01",
        "title": "Untitled",
        "text": text.strip(),
    }]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        text, warnings = read_text(args.source)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except (OSError, ImportError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    result = {
        "source": str(args.source.resolve()),
        "warnings": warnings,
        "chapters": split_chapters(
            text,
            args.source.suffix.lower() in {".md", ".markdown"},
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
