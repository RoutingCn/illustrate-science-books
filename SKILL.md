---
name: illustrate-science-books
description: Use when planning or creating illustrations for popular-science books, educational manuscripts, full books or single chapters, pasted text, TXT/Markdown/DOCX/PDF drafts, reference-image or written-style briefs, scientific diagrams, charts, maps, sample approval, or HTML book-layout previews.
---

# Illustrate Science Books

Create scientifically responsible, visually consistent book illustrations. Keep
`illustration-manifest.json` as the structured source of truth, and never begin
batch generation before explicit sample approval.

## Command context

Run every bundled script command from the current Skill root directory—the
directory containing this `SKILL.md`, `scripts/`, and `references/`. Do not
assume the user's book project working directory contains `scripts/`. If the
shell is elsewhere, resolve the Skill root as `SKILL_DIR` and invoke scripts by
absolute path, for example:

```powershell
$SKILL_DIR = (Resolve-Path 'PATH/TO/illustrate-science-books').Path
python "$SKILL_DIR/scripts/validate_manifest.py" "PROJECT/illustration-manifest.json"
```

## Workflow

1. Read `references/intake-and-manuscript.md`. Confirm whole-book or
   single-chapter mode, audience, input format, per-chapter counts, style inputs,
   online fact-check choice, and HTML-preview choice.
2. For manuscript files, run:
   `python scripts/extract_manuscript.py SOURCE --output PROJECT/manuscript/extracted.json`
   Review uncertain chapter boundaries and OCR warnings with the user.
3. Create the project with the actual CLI:
   `python scripts/create_project.py work/my-book --title "Water Stories" --mode whole-book --fact-check manuscript-only --html-preview`
   Valid `--mode` values are `whole-book` and `single-chapter`; valid
   `--fact-check` values are `user-selected`, `online`, and `manuscript-only`.
   Add `--html-preview`, `--illustrations-per-chapter N`, `--aspect-ratio RATIO`,
   or `--print-size SIZE` when applicable.
   Treat `user-selected` as a planning-only placeholder. Before sample
   generation, change `project.fact_check` to `online` or `manuscript-only`.
4. Read `references/style-references.md` and
   `references/visual-bible.md`. Analyze reference images and written style
   descriptions; create one visual bible for the whole book.
5. Read `references/illustration-planning.md`. Plan every chapter, honor or
   confirm its requested count, populate the manifest, and show the plan.
6. Load only the modules needed for planned items:
   - scenes, narrative, and metaphor: `references/concept-illustrations.md`
   - structures and processes: `references/scientific-diagrams.md`
   - quantitative or geographic material: `references/charts-and-maps.md`
7. Read `references/prompt-construction.md`. Generate 1–2 representative sample
   images, and record prompts, placements, figure numbers, titles, captions,
   sources, and files.
8. Read `references/approval-gate.md`. Present the samples and stop.
9. After explicit approval, record `approved`, `approved_text`, `approved_at`,
   and `sample_ids` in the manifest, then generate chapter by chapter. Read
   `references/qa-checklist.md`; QA each chapter before continuing.
10. Validate state and files with:
    `python scripts/validate_manifest.py PROJECT/illustration-manifest.json`
11. If requested, read `references/html-layout-preview.md` and render the
    offline HTML book-interior preview.
12. Deliver the images, chapter placements, figure numbers, figure titles,
    figure captions, prompts, source records, visual bible, manifest, QA status,
    and optional HTML preview.

## Non-negotiable rules

- Do not treat silence, vague acceptance, or approval with unresolved changes as
  permission to batch-generate.
- `fact_check: user-selected` may exist only while project status is `planning`.
  Sample generation requires `online` or `manuscript-only`.
- Any item status representing batch work requires complete sample-approval
  evidence as defined in `references/approval-gate.md`.
- Do not invent scientific data, labels, geography, scale, topology, or causal
  relationships. Keep exact text, values, arrows, formulas, charts, and map
  geometry deterministic.
- Follow the user's fact-check choice. If online verification is disabled,
  identify claims as manuscript-based; never imply external verification.
- Do not prompt a model with a living artist's name to copy that artist's
  recognizable style. Translate the request into non-exclusive visual
  attributes and establish an original direction.
- Treat the visual bible and approved samples as the cross-chapter consistency
  contract. Pause on systemic drift or unresolved scientific risk.

Validate the manifest before sample review, batch generation, HTML rendering,
and final delivery.
