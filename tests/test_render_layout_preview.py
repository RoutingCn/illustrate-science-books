import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "render_layout_preview.py"


def manifest_with_file(file_value):
    return {
        "project": {"title": "水的故事"},
        "chapters": [{
            "id": "chapter-01",
            "title": "第一章 水循环",
            "excerpt": "水在海洋、空气与陆地之间循环。",
            "illustrations": [{
                "id": "ch01-fig01",
                "figure_number": "图 1-1",
                "title": "水循环过程",
                "placement": "第一段后",
                "purpose": "解释循环过程",
                "type": "scientific-diagram",
                "layout": "full-width",
                "caption": "水在海洋、空气与陆地之间循环。",
                "sources": ["用户书稿"],
                "status": "delivered",
                "file": file_value,
            }],
        }],
    }


def run_renderer(project, manifest):
    manifest_path = project / "illustration-manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False),
        encoding="utf-8",
    )
    output = project / "delivery" / "book-layout-preview.html"
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(manifest_path), "--output", str(output)],
        capture_output=True,
        text=True,
    )
    return result, output


def test_renders_book_like_offline_html(tmp_path):
    project = tmp_path / "book"
    image_dir = project / "delivery" / "images"
    image_dir.mkdir(parents=True)
    (image_dir / "ch01-fig01.png").write_bytes(b"fake")
    result, output = run_renderer(
        project,
        manifest_with_file("delivery/images/ch01-fig01.png"),
    )
    assert result.returncode == 0, result.stderr
    html = output.read_text(encoding="utf-8")
    assert "<title>水的故事 — 配图排版预览</title>" in html
    assert "第一章 水循环" in html
    assert "图 1-1" in html
    assert "水循环过程" in html
    assert "水在海洋、空气与陆地之间循环。" in html
    assert "images/ch01-fig01.png" in html
    assert "@media print" in html


@pytest.mark.parametrize("file_value", ["../outside.png", None])
def test_rejects_image_paths_outside_project_root(tmp_path, file_value):
    project = tmp_path / "book"
    (project / "delivery").mkdir(parents=True)
    outside = tmp_path / "outside.png"
    outside.write_bytes(b"fake")
    value = str(outside.resolve()) if file_value is None else file_value
    result, _ = run_renderer(project, manifest_with_file(value))
    assert result.returncode == 1
    assert "project root" in result.stderr.lower()
    assert "traceback" not in result.stderr.lower()


def test_rejects_symlink_image_that_resolves_outside_project_root(tmp_path):
    project = tmp_path / "book"
    image_dir = project / "delivery" / "images"
    image_dir.mkdir(parents=True)
    outside_dir = tmp_path / "outside-symlink-target"
    outside_dir.mkdir()
    outside = outside_dir / "image.png"
    outside.write_bytes(b"fake")
    link = image_dir / "linked"
    try:
        os.symlink(outside_dir, link, target_is_directory=True)
    except OSError as exc:
        if os.name != "nt":
            pytest.skip(f"symlinks unavailable: {exc}")
        result = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(outside_dir)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            pytest.skip(f"directory junctions unavailable: {result.stderr}")
    result, _ = run_renderer(
        project,
        manifest_with_file("delivery/images/linked/image.png"),
    )
    assert result.returncode == 1
    assert "project root" in result.stderr.lower()


def test_percent_encodes_each_image_url_path_segment(tmp_path):
    project = tmp_path / "book"
    image_dir = project / "delivery" / "插图 集"
    image_dir.mkdir(parents=True)
    (image_dir / "水 循环.png").write_bytes(b"fake")
    result, output = run_renderer(
        project,
        manifest_with_file("delivery/插图 集/水 循环.png"),
    )
    assert result.returncode == 0, result.stderr
    html = output.read_text(encoding="utf-8")
    assert (
        "%E6%8F%92%E5%9B%BE%20%E9%9B%86/"
        "%E6%B0%B4%20%E5%BE%AA%E7%8E%AF.png"
    ) in html


@pytest.mark.parametrize(
    ("manifest", "expected_error"),
    [
        ([], "top-level manifest must be an object"),
        (
            {"project": {"title": "水的故事"}, "chapters": [None]},
            "chapter must be an object",
        ),
    ],
)
def test_rejects_invalid_manifest_containers_without_traceback(
    tmp_path,
    manifest,
    expected_error,
):
    project = tmp_path / "book"
    project.mkdir()
    result, _ = run_renderer(project, manifest)
    assert result.returncode == 1
    assert expected_error in result.stderr.lower()
    assert "traceback" not in result.stderr.lower()
