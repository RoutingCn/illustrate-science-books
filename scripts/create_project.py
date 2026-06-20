#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument(
        "--mode",
        choices=["whole-book", "single-chapter"],
        required=True,
    )
    parser.add_argument(
        "--fact-check",
        choices=["user-selected", "online", "manuscript-only"],
        default="user-selected",
    )
    parser.add_argument("--html-preview", action="store_true")
    parser.add_argument("--illustrations-per-chapter", type=int, default=3)
    parser.add_argument("--aspect-ratio", default="4:3")
    parser.add_argument("--print-size", default="half-page")
    args = parser.parse_args()

    target = args.target.resolve()
    for relative in [
        "manuscript", "test-samples", "chapters", "delivery/images",
    ]:
        (target / relative).mkdir(parents=True, exist_ok=True)

    (target / "visual-bible.md").write_text(
        "# Visual Bible\n\nStatus: draft\n",
        encoding="utf-8",
    )
    (target / "source-records.md").write_text(
        "# Source Records\n\n",
        encoding="utf-8",
    )
    manifest = {
        "project": {
            "title": args.title,
            "mode": args.mode,
            "fact_check": args.fact_check,
            "status": "planning",
            "html_preview": args.html_preview,
            "sample_approval": {
                "approved": False,
                "approved_text": "",
                "approved_at": "",
                "sample_ids": [],
            },
        },
        "defaults": {
            "illustrations_per_chapter": args.illustrations_per_chapter,
            "aspect_ratio": args.aspect_ratio,
            "print_size": args.print_size,
        },
        "chapters": [],
    }
    (target / "illustration-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
