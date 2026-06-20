import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "validate_manifest.py"


def run_validator(tmp_path: Path, manifest):
    path = tmp_path / "illustration-manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        capture_output=True,
        text=True,
    )


def valid_manifest():
    return {
        "project": {
            "title": "测试书",
            "mode": "whole-book",
            "fact_check": "manuscript-only",
            "status": "sample-review",
            "html_preview": True,
        },
        "defaults": {
            "illustrations_per_chapter": 2,
            "aspect_ratio": "4:3",
            "print_size": "half-page",
        },
        "chapters": [{
            "id": "chapter-01",
            "title": "第一章",
            "requested_count": 1,
            "illustrations": [{
                "id": "ch01-fig01",
                "figure_number": "图 1-1",
                "title": "水循环",
                "placement": "第一节第二段后",
                "purpose": "解释水循环",
                "type": "scientific-diagram",
                "layout": "half-page",
                "caption": "水循环示意图",
                "prompt": "A clear water-cycle diagram",
                "scientific_constraints": ["水循环方向准确"],
                "verification_need": "核对循环方向",
                "aspect_ratio": "4:3",
                "print_size": "half-page",
                "sources": [],
                "verification_note": "仅依据用户书稿",
                "status": "planned",
                "file": None,
            }],
        }],
    }


def test_accepts_valid_manifest(tmp_path):
    result = run_validator(tmp_path, valid_manifest())
    assert result.returncode == 0
    assert "VALID" in result.stdout


def test_rejects_duplicate_illustration_ids(tmp_path):
    manifest = valid_manifest()
    duplicate = dict(manifest["chapters"][0]["illustrations"][0])
    manifest["chapters"][0]["illustrations"].append(duplicate)
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert "duplicate illustration id" in result.stderr.lower()


def test_rejects_batch_state_without_sample_approval(tmp_path):
    manifest = valid_manifest()
    manifest["project"]["status"] = "batch-generation"
    manifest["project"]["sample_approval"] = {"approved": False}
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert "explicit sample approval" in result.stderr.lower()


@pytest.mark.parametrize(
    "status",
    ["batch-generated", "qa-passed", "delivered"],
)
def test_advanced_item_status_requires_complete_sample_approval(tmp_path, status):
    manifest = valid_manifest()
    item = manifest["chapters"][0]["illustrations"][0]
    item["status"] = status
    if status == "delivered":
        image = tmp_path / "delivery" / "images" / "ch01-fig01.png"
        image.parent.mkdir(parents=True)
        image.write_bytes(b"fake")
        item["file"] = "delivery/images/ch01-fig01.png"
    manifest["project"]["sample_approval"] = {"approved": True}
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert "complete sample approval" in result.stderr.lower()


@pytest.mark.parametrize(
    ("approval", "missing_field"),
    [
        (
            {
                "approved": True,
                "approved_text": "",
                "approved_at": "2026-06-20T10:00:00+08:00",
                "sample_ids": ["ch01-fig01"],
            },
            "approved_text",
        ),
        (
            {
                "approved": True,
                "approved_text": "通过",
                "approved_at": "",
                "sample_ids": ["ch01-fig01"],
            },
            "approved_at",
        ),
        (
            {
                "approved": True,
                "approved_text": "通过",
                "approved_at": "2026-06-20T10:00:00+08:00",
                "sample_ids": [],
            },
            "sample_ids",
        ),
    ],
)
def test_batch_project_requires_each_sample_approval_field(
    tmp_path,
    approval,
    missing_field,
):
    manifest = valid_manifest()
    manifest["project"]["status"] = "batch-generation"
    manifest["project"]["sample_approval"] = approval
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert missing_field in result.stderr.lower()


def test_accepts_complete_sample_approval_for_advanced_item(tmp_path):
    manifest = valid_manifest()
    manifest["project"]["sample_approval"] = {
        "approved": True,
        "approved_text": "通过，开始批量生成",
        "approved_at": "2026-06-20T10:00:00+08:00",
        "sample_ids": ["ch01-fig01"],
    }
    manifest["chapters"][0]["illustrations"][0]["status"] = "batch-generated"
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(
    "status",
    [
        "sample-review",
        "visual-bible-revision",
        "batch-generation",
        "qa",
        "delivered",
    ],
)
def test_user_selected_fact_check_cannot_advance_beyond_planning(
    tmp_path,
    status,
):
    manifest = valid_manifest()
    manifest["project"]["fact_check"] = "user-selected"
    manifest["project"]["status"] = status
    if status in {"batch-generation", "qa", "delivered"}:
        manifest["project"]["sample_approval"] = {
            "approved": True,
            "approved_text": "通过",
            "approved_at": "2026-06-20T10:00:00+08:00",
            "sample_ids": ["ch01-fig01"],
        }
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert "fact_check=user-selected" in result.stderr


@pytest.mark.parametrize(
    "field",
    [
        "figure_number",
        "title",
        "scientific_constraints",
        "verification_need",
        "aspect_ratio",
        "print_size",
    ],
)
def test_rejects_item_missing_extended_required_field(tmp_path, field):
    manifest = valid_manifest()
    del manifest["chapters"][0]["illustrations"][0][field]
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert field in result.stderr


def test_rejects_delivered_item_with_missing_file(tmp_path):
    manifest = valid_manifest()
    item = manifest["chapters"][0]["illustrations"][0]
    item["status"] = "delivered"
    item["file"] = "delivery/images/missing.png"
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert "does not exist" in result.stderr.lower()


@pytest.mark.parametrize(
    ("mutate", "expected"),
    [
        (lambda manifest: [], "top-level manifest must be an object"),
        (lambda manifest: {**manifest, "project": []}, "project must be an object"),
        (lambda manifest: {**manifest, "defaults": []}, "defaults must be an object"),
        (lambda manifest: {**manifest, "chapters": {}}, "chapters must be an array"),
        (
            lambda manifest: {**manifest, "chapters": [[]]},
            "chapter must be an object",
        ),
        (
            lambda manifest: {
                **manifest,
                "chapters": [{
                    **manifest["chapters"][0],
                    "illustrations": {},
                }],
            },
            "illustrations must be an array",
        ),
        (
            lambda manifest: {
                **manifest,
                "chapters": [{
                    **manifest["chapters"][0],
                    "illustrations": [[]],
                }],
            },
            "illustration must be an object",
        ),
        (
            lambda manifest: {
                **manifest,
                "chapters": [{
                    **manifest["chapters"][0],
                    "illustrations": [{
                        **manifest["chapters"][0]["illustrations"][0],
                        "sources": {},
                    }],
                }],
            },
            "sources must be an array",
        ),
        (
            lambda manifest: {
                **manifest,
                "project": {
                    **manifest["project"],
                    "sample_approval": [],
                },
            },
            "sample_approval must be an object",
        ),
    ],
)
def test_rejects_invalid_container_types_without_traceback(
    tmp_path,
    mutate,
    expected,
):
    result = run_validator(tmp_path, mutate(valid_manifest()))
    assert result.returncode == 1
    assert expected in result.stderr.lower()
    assert "traceback" not in result.stderr.lower()


@pytest.mark.parametrize("file_value", ["../outside.png", None])
def test_rejects_file_paths_outside_project_root(tmp_path, file_value):
    outside = tmp_path.parent / "outside.png"
    outside.write_bytes(b"fake")
    manifest = valid_manifest()
    item = manifest["chapters"][0]["illustrations"][0]
    item["status"] = "delivered"
    item["file"] = str(outside) if file_value is None else file_value
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert "project root" in result.stderr.lower()


def test_rejects_symlink_file_that_resolves_outside_project_root(tmp_path):
    outside_dir = tmp_path.parent / "outside-symlink-target"
    outside_dir.mkdir()
    outside = outside_dir / "image.png"
    outside.write_bytes(b"fake")
    link = tmp_path / "linked"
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
    manifest = valid_manifest()
    item = manifest["chapters"][0]["illustrations"][0]
    item["status"] = "delivered"
    item["file"] = "linked/image.png"
    result = run_validator(tmp_path, manifest)
    assert result.returncode == 1
    assert "project root" in result.stderr.lower()
