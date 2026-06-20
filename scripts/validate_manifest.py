#!/usr/bin/env python3
import json
import sys
from pathlib import Path

PROJECT_STATUSES = {
    "planning", "sample-review", "visual-bible-revision",
    "batch-generation", "qa", "delivered",
}
ITEM_STATUSES = {
    "planned", "sample-generated", "sample-approved",
    "batch-generated", "qa-passed", "delivered",
    "needs-fact-check", "needs-regeneration",
    "needs-layout-fix", "blocked-by-source",
}
REQUIRED_ITEM_FIELDS = {
    "id", "figure_number", "title", "placement", "purpose", "type", "layout",
    "caption", "prompt", "scientific_constraints", "verification_need",
    "aspect_ratio", "print_size", "sources", "status", "file",
}
APPROVAL_REQUIRED_ITEM_STATUSES = {"batch-generated", "qa-passed", "delivered"}


def sample_approval_errors(approval: dict) -> list[str]:
    errors: list[str] = []
    if approval.get("approved") is not True:
        errors.append(
            "explicit sample approval is required; "
            "complete sample approval requires approved=true"
        )
    if not isinstance(approval.get("approved_text"), str) or not approval[
        "approved_text"
    ].strip():
        errors.append("complete sample approval requires non-empty approved_text")
    if not isinstance(approval.get("approved_at"), str) or not approval[
        "approved_at"
    ].strip():
        errors.append("complete sample approval requires non-empty approved_at")
    sample_ids = approval.get("sample_ids")
    if not isinstance(sample_ids, list) or not sample_ids:
        errors.append("complete sample approval requires non-empty sample_ids")
    return errors


def project_file(root: Path, file_value) -> tuple[Path | None, str | None]:
    if file_value is None:
        return None, None
    if not isinstance(file_value, str) or not file_value:
        return None, "file must be a non-empty relative path within project root"
    relative = Path(file_value)
    if relative.is_absolute() or ".." in relative.parts:
        return None, "file must be a relative path within project root"
    try:
        resolved_root = root.resolve()
        resolved = (resolved_root / relative).resolve()
        resolved.relative_to(resolved_root)
    except (OSError, RuntimeError, ValueError):
        return None, "file must resolve within project root"
    return resolved, None


def validate(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["top-level manifest must be an object"]

    project = data.get("project", {})
    if not isinstance(project, dict):
        errors.append("project must be an object")
        project = {}
    defaults = data.get("defaults", {})
    if not isinstance(defaults, dict):
        errors.append("defaults must be an object")

    if not project.get("title"):
        errors.append("project.title is required")
    if project.get("mode") not in {"whole-book", "single-chapter"}:
        errors.append("project.mode must be whole-book or single-chapter")
    if project.get("status") not in PROJECT_STATUSES:
        errors.append("invalid project.status")
    if (
        project.get("fact_check") == "user-selected"
        and project.get("status") != "planning"
    ):
        errors.append(
            "fact_check=user-selected is allowed only while project.status=planning"
        )
    approval = project.get("sample_approval", {})
    if not isinstance(approval, dict):
        errors.append("sample_approval must be an object")
        approval = {}
    approval_required = project.get("status") in {
        "batch-generation", "qa", "delivered",
    }

    seen: set[str] = set()
    root = path.parent
    chapters = data.get("chapters", [])
    if not isinstance(chapters, list):
        errors.append("chapters must be an array")
        chapters = []
    for chapter in chapters:
        if not isinstance(chapter, dict):
            errors.append("chapter must be an object")
            continue
        if not chapter.get("id") or not chapter.get("title"):
            errors.append("each chapter requires id and title")
        illustrations = chapter.get("illustrations", [])
        if not isinstance(illustrations, list):
            errors.append(
                f"{chapter.get('id', 'chapter')}: illustrations must be an array"
            )
            illustrations = []
        if chapter.get("requested_count") != len(illustrations):
            errors.append(
                f"{chapter.get('id', 'chapter')}: "
                "requested_count does not match illustrations"
            )
        for item in illustrations:
            if not isinstance(item, dict):
                errors.append("illustration must be an object")
                continue
            missing = REQUIRED_ITEM_FIELDS - item.keys()
            if missing:
                errors.append(
                    f"{item.get('id', 'illustration')}: "
                    f"missing fields {sorted(missing)}"
                )
            item_id = item.get("id")
            if isinstance(item_id, str):
                if item_id in seen:
                    errors.append(f"duplicate illustration id: {item_id}")
                seen.add(item_id)
            else:
                errors.append("illustration id must be a string")
            if not isinstance(item.get("sources"), list):
                errors.append(f"{item_id}: sources must be an array")
            if item.get("status") not in ITEM_STATUSES:
                errors.append(f"{item_id}: invalid status")
            if item.get("status") in APPROVAL_REQUIRED_ITEM_STATUSES:
                approval_required = True
            resolved_file, file_error = project_file(root, item.get("file"))
            if file_error:
                errors.append(f"{item_id}: {file_error}")
            if item.get("status") == "delivered":
                if resolved_file is None:
                    if not file_error:
                        errors.append(f"{item_id}: delivered file does not exist")
                elif not resolved_file.is_file():
                    errors.append(f"{item_id}: delivered file does not exist")
    if approval_required:
        errors.extend(sample_approval_errors(approval))
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_manifest.py MANIFEST.json", file=sys.stderr)
        return 2
    path = Path(sys.argv[1]).resolve()
    try:
        errors = validate(path)
    except (OSError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"VALID: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
