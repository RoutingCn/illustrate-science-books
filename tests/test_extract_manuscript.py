import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "extract_manuscript.py"
FIXTURES = Path(__file__).parent / "fixtures"


def run_extract(source: Path, output: Path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(source), "--output", str(output)],
        capture_output=True,
        text=True,
    )


def test_extracts_markdown_headings(tmp_path):
    output = tmp_path / "book.json"
    result = run_extract(FIXTURES / "sample.md", output)
    assert result.returncode == 0, result.stderr
    data = json.loads(output.read_text(encoding="utf-8"))
    assert [c["title"] for c in data["chapters"]] == [
        "第一章 水从哪里来", "第二章 云为什么会下雨",
    ]
    assert "太阳使水变成水蒸气" in data["chapters"][0]["text"]


def test_extracts_plain_text_chapter_markers(tmp_path):
    output = tmp_path / "book.json"
    result = run_extract(FIXTURES / "sample.txt", output)
    assert result.returncode == 0, result.stderr
    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data["chapters"]) == 2
    assert data["chapters"][1]["title"] == "第二章 行星为什么不发光"


def test_extracts_docx_paragraphs(tmp_path):
    from docx import Document

    source = tmp_path / "sample.docx"
    document = Document()
    document.add_paragraph("第一章 细胞")
    document.add_paragraph("细胞是生命活动的基本单位。")
    document.save(source)
    output = tmp_path / "book.json"
    result = run_extract(source, output)
    assert result.returncode == 0, result.stderr
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data["chapters"][0]["title"] == "第一章 细胞"
    assert "基本单位" in data["chapters"][0]["text"]


def test_flags_pdf_pages_without_extractable_text(tmp_path):
    from pypdf import PdfWriter

    source = tmp_path / "scan-like.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=400)
    with source.open("wb") as stream:
        writer.write(stream)
    output = tmp_path / "book.json"
    result = run_extract(source, output)
    assert result.returncode == 0, result.stderr
    data = json.loads(output.read_text(encoding="utf-8"))
    assert any("OCR may be required" in warning for warning in data["warnings"])


def test_rejects_unsupported_extension(tmp_path):
    source = tmp_path / "sample.csv"
    source.write_text("x,y", encoding="utf-8")
    result = run_extract(source, tmp_path / "out.json")
    assert result.returncode == 2
    assert "unsupported" in result.stderr.lower()
