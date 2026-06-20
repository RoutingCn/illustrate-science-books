import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "create_project.py"


def test_creates_project_tree_and_manifest(tmp_path):
    target = tmp_path / "my-book"
    result = subprocess.run(
        [
            sys.executable, str(SCRIPT), str(target),
            "--title", "宇宙入门",
            "--mode", "whole-book",
            "--fact-check", "manuscript-only",
            "--html-preview",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    for relative in [
        "manuscript", "test-samples", "chapters",
        "delivery/images", "visual-bible.md",
        "source-records.md", "illustration-manifest.json",
    ]:
        assert (target / relative).exists()
    manifest = json.loads(
        (target / "illustration-manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["project"]["title"] == "宇宙入门"
    assert manifest["project"]["status"] == "planning"
    assert manifest["project"]["html_preview"] is True
    assert manifest["project"]["sample_approval"] == {
        "approved": False,
        "approved_text": "",
        "approved_at": "",
        "sample_ids": [],
    }
