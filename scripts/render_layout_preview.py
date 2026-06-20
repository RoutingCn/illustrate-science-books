#!/usr/bin/env python3
import argparse
import html
import json
import os
import sys
from pathlib import Path
from urllib.parse import quote


def esc(value) -> str:
    return html.escape(str(value or ""))


def project_file(project_root: Path, file_value) -> Path | None:
    if file_value is None:
        return None
    if not isinstance(file_value, str) or not file_value:
        raise ValueError(
            "file must be a non-empty relative path within project root"
        )
    relative = Path(file_value)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("file must be a relative path within project root")
    resolved_root = project_root.resolve()
    resolved = (resolved_root / relative).resolve()
    try:
        resolved.relative_to(resolved_root)
    except ValueError as exc:
        raise ValueError("file must resolve within project root") from exc
    return resolved


def validate_preview_containers(data) -> None:
    if not isinstance(data, dict):
        raise ValueError("top-level manifest must be an object")
    project = data.get("project", {})
    if not isinstance(project, dict):
        raise ValueError("project must be an object")
    chapters = data.get("chapters", [])
    if not isinstance(chapters, list):
        raise ValueError("chapters must be an array")
    for chapter in chapters:
        if not isinstance(chapter, dict):
            raise ValueError("chapter must be an object")
        illustrations = chapter.get("illustrations", [])
        if not isinstance(illustrations, list):
            raise ValueError("illustrations must be an array")
        for item in illustrations:
            if not isinstance(item, dict):
                raise ValueError("illustration must be an object")
            if not isinstance(item.get("sources", []), list):
                raise ValueError("sources must be an array")


def render_figure(item: dict, output: Path, project_root: Path) -> str:
    image = project_file(project_root, item.get("file"))
    if image and image.is_file():
        relative = Path(os.path.relpath(image, output.parent)).as_posix()
        image_url = quote(relative, safe="/")
        visual = f'<img src="{esc(image_url)}" alt="{esc(item.get("caption"))}">'
    else:
        visual = (
            f'<div class="placeholder">'
            f'待补充：{esc(item.get("status", "planned"))}</div>'
        )
    sources = "；".join(map(str, item.get("sources", []))) or "未记录"
    return f"""
    <figure class="{esc(item.get('layout', 'full-width'))}">
      <div class="placement">建议位置：{esc(item.get('placement'))}</div>
      {visual}
      <figcaption>
        <span class="figure-number">{esc(item.get('figure_number'))}</span>
        <span class="figure-title">{esc(item.get('title'))}</span>
        <span class="figure-caption">{esc(item.get('caption'))}</span>
      </figcaption>
      <div class="sources">来源：{esc(sources)}</div>
    </figure>
    """


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = args.manifest.resolve()
        output = args.output.resolve()
        data = json.loads(manifest.read_text(encoding="utf-8"))
        validate_preview_containers(data)
        project_root = manifest.parent
        css_path = (
            Path(__file__).parents[1]
            / "assets"
            / "templates"
            / "book-layout.css"
        )
        css = css_path.read_text(encoding="utf-8")
        title = data.get("project", {}).get("title", "未命名图书")
        toc = "".join(
            f'<li><a href="#{esc(chapter.get("id"))}">'
            f'{esc(chapter.get("title"))}</a></li>'
            for chapter in data.get("chapters", [])
        )
        chapters = []
        for chapter in data.get("chapters", []):
            figures = "".join(
                render_figure(item, output, project_root)
                for item in chapter.get("illustrations", [])
            )
            chapters.append(f"""
        <article id="{esc(chapter.get('id'))}">
          <h2>{esc(chapter.get('title'))}</h2>
          <p>{esc(chapter.get('excerpt', ''))}</p>
          {figures}
        </article>
        """)
        document = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)} — 配图排版预览</title>
  <style>{css}</style>
</head>
<body>
  <nav><h1>{esc(title)}</h1><ol class="toc">{toc}</ol></nav>
  {''.join(chapters)}
</body>
</html>
"""
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(document, encoding="utf-8")
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
