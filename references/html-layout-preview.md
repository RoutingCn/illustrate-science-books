# HTML Layout Preview

Generate the offline HTML book-interior preview only when requested. It is a
layout reference, not a publication master.

Run bundled commands from the current Skill root directory, not from the user's
book project directory. If the shell is elsewhere, set `SKILL_DIR` to the
absolute Skill root and invoke scripts as
`python "$SKILL_DIR/scripts/SCRIPT_NAME.py" ...`.

1. Add a short `excerpt` to each chapter entry in the manifest.
2. Ensure every illustration has distinct `figure_number`, `title`, and
   `caption` fields. The validator enforces all three fields.
3. From the Skill root, validate the manifest:

   ```powershell
   python scripts/validate_manifest.py PROJECT/illustration-manifest.json
   ```

4. From the Skill root, render:

   ```powershell
   python scripts/render_layout_preview.py PROJECT/illustration-manifest.json --output PROJECT/delivery/book-layout-preview.html
   ```

5. Open the result offline and verify chapter order, excerpts, image paths,
   placements, figure numbers, titles, captions, sources, placeholders, print
   styles, and layout classes. The renderer must output `figure_number`, `title`,
   and `caption` distinctly for every figure.

Keep the preview synchronized with the validated manifest. Do not hand-edit it
into a competing source of truth.
