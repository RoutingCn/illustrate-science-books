# Intake and Manuscript

## Intake checklist

Record:

- title and `whole-book` or `single-chapter` mode
- reader age, reading level, publication context, language, and accessibility needs
- pasted text or source file: plain text, TXT, Markdown, DOCX, or PDF
- chapter scope and requested illustration count for each chapter
- reference images and/or written style description
- default aspect ratio, print size, trim/bleed assumptions, and delivery formats
- fact-check choice: `online`, `manuscript-only`, or `user-selected`
- whether an offline HTML book-interior preview is requested

Do not silently choose online verification. Explain that `online` permits
external source checking, `manuscript-only` confines claims to the supplied
text, and `user-selected` is a planning-only placeholder. A project with
`fact_check: user-selected` must remain in `planning`; before generating any
sample, update it to `online` or `manuscript-only`.

## Extraction

Run bundled commands from the current Skill root directory, not from the user's
book project directory. If the shell is elsewhere, set `SKILL_DIR` to the
absolute Skill root and invoke
`python "$SKILL_DIR/scripts/extract_manuscript.py" ...`.

From the Skill root, extract a file with:

```powershell
python scripts/extract_manuscript.py SOURCE --output PROJECT/manuscript/extracted.json
```

The script accepts `.txt`, `.md`, `.markdown`, `.docx`, and `.pdf`. For pasted
text, preserve the supplied text directly in the project rather than inventing
a conversion step.

## Chapter boundaries

- Preserve original headings and stable chapter IDs.
- Show uncertain or conflicting chapter detection before planning.
- Never silently merge chapters with conflicting numbering.
- In single-chapter mode, keep the chapter's relationship to the larger book if
  the user supplies that context.

## OCR and text risk

An empty extracted PDF page may be a scan requiring OCR; the bundled extractor
warns but does not perform OCR. Mark uncertain numerals, formulas, scientific
names, labels, and units. Do not use uncertain OCR text as the basis for a
precise diagram, chart, or map.
