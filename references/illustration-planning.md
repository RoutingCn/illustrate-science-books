# Illustration Planning

Select knowledge anchors rather than evenly spaced paragraphs. Each planned item
must record:

- stable ID, chapter, source passage, and precise placement
- `figure_number`: publication-facing identifier such as `Figure 2-3` or `图 2-3`
- `title`: short figure title naming what the image shows
- `caption`: reader-facing explanatory text printed with the figure
- one teaching purpose and intended reader takeaway
- type: concept illustration, scientific diagram, chart, or map
- scene or structure, scientific constraints, and verification need
- layout class, aspect ratio, and print size
- prompt, sources, status, and output file

Treat `figure_number`, `title`, and `caption` as distinct manifest semantics.
All three are required project fields enforced by the manifest validator. Keep
them stable and synchronized with sample review, HTML rendering, and final
delivery. The HTML renderer must render the figure number, title, and caption as
distinct book-layout elements rather than collapsing them into one caption.

Honor user-specified counts per chapter. If counts are absent, recommend them
from chapter length, concept density, difficulty, reader age, layout constraints,
and duplication risk. Show the chapter plan and count recommendations before
generation.

Choose 1–2 samples that expose the hardest reusable decisions in the visual
system. For a mixed book, prefer one concept illustration and one precise
scientific diagram. Samples are for approval, not the start of hidden batch work.

After approval, generate and QA one chapter at a time. Pause when a chapter
reveals visual drift, a missing source, or a scientific issue that may affect
later chapters.
