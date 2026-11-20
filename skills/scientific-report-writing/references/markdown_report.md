# Markdown report format

The report is one Markdown file, `analysis.md`, at the analysis root. Markdown is
chosen because VS Code renders it without an extension, GitHub renders it in place,
its diffs are readable, and it stays small: figures are linked, never embedded.

## File and sections

```markdown
# A finding-led title

## Summary

One paragraph.

## Results

### The heading states the finding

Narrative, figures and tables.

## Limitations

One to three paragraphs.

## Methods

### Data and samples

### Processing and quality control

### Statistical analysis

### Software and reproducibility
```

Use one H1, the four H2 sections in that order, and H3 for claim and method
subsections. A `## References` section may follow Methods; its text is excluded from
the word count. Do not add a table of contents, navigation cards or a dashboard.

## Figures

```markdown
![Shared UMAP of the four samples after QC](figs/post_qc_umap.jpeg)

**Figure 2.** The 15,253 retained singlets on the post-QC UMAP, coloured by sample
(NW 3,727; NM_1 4,403; NM_2 4,652; NMA 2,471). Coordinates are fitted on the retained
cells only and are not comparable with the unfiltered diagnostic map. The display
shows sample structure, not a partition.
```

Rules:

- Put the image on its own line, then a blank line, then the caption paragraph.
- Begin the caption with `**Figure N.**`, numbered sequentially from 1.
- Link a relative path, normally `figs/<name>.jpeg`. Keep the existing figure file;
  do not re-encode or copy it into a second location.
- Write short alt text in the square brackets for accessibility; the caption carries
  the comparison, unit, n and takeaway.
- Name panels in the caption only where they carry distinct evidence: `(A)`, `(B)`.
- Cite the figure in Results as `Figure N` where its claim is made. The checker
  requires at least one in-text citation per figure and rejects a citation without a
  display.

Do not use `<figure>`, `<img>`, inline CSS, `data:` URIs or a base64-embedded image.
A 27 MB HTML file with embedded images is the failure this format removes.

## Tables

```markdown
**Table 1.** Cells retained by sample after cell QC and doublet removal. Percentages
are of Cell Ranger-called cells.

| Sample | Called | After cell QC | Predicted singlets |
| --- | ---: | ---: | ---: |
| NW | 4,509 | 4,011 (89.0%) | 3,727 |
```

- Put the caption immediately above the table, beginning `**Table N.**`.
- Use a GitHub-flavoured pipe table; keep one header row and a separator row.
- Put units in the header or the caption. Avoid merged cells and multi-row headers.
- Cite the table in Results as `Table N`.
- A table counts as one display; a figure counts as one display regardless of panel
  count.

## Mathematics and symbols

Use `$...$` for inline mathematics and `$$...$$` for a block. VS Code renders both
with KaTeX. Escape a literal dollar sign. Prefer plain words for a statistic that a
reader will not compute with, such as "89.0% of neighbours" rather than a formula.

## Links and cross-references

Use relative links for local files, for example
`[reference representation](reference_representation/README.md)`. Do not put an
absolute `/data/...` path in the report; cite it in the Methods prose instead. Local
file targets are checked; heading anchors and external URLs are reported but not
verified. Do not link a `.html` report as the maintained account.

## Reading the report in VS Code

- `Ctrl+Shift+V` opens the rendered preview in the current tab.
- `Ctrl+K V` opens the preview beside the source and follows edits.
- Relative images, pipe tables and KaTeX render in the built-in preview with no
  extension. Mermaid is available if a diagram is genuinely needed.
- To open `.md` files rendered by default, add to VS Code settings:

  ```json
  "workbench.editorAssociations": {
    "*.md": "vscode.markdown.preview.editor"
  }
  ```

- VS Code 1.131 and later also has an experimental Markdown Editor that renders the
  document and edits it in place; use **View: Reopen Editor With…** to select it.
- `markdown.validate.enabled` turns on local link checking in the editor.

If a relative image does not appear, confirm the path is relative to the Markdown
file's folder. Images over plain `http` are blocked by the preview's default security
setting; local relative images are not.

## Mechanical checker

```bash
python /path/to/scientific-report-writing/scripts/check_report.py analysis.md
python /path/to/scientific-report-writing/scripts/check_report.py analysis.md --json
```

Exit codes are 0 for passed checks, 1 for report problems, and 2 for command or input
errors. The command is read-only and makes no network requests. `--json` records
counts, findings and the report and checker SHA256s for the existing run record.

Checks cover: one H1; the four required H2 sections present and in order; the word
and display ceilings; sequential figure captions paired with images; sequential table
captions above tables; every figure and table cited in Results and no citation without
a display; local image and link targets; unresolved template placeholders; HTML tags
and base64 data URIs. Per-section word counts are reported.

The checker does not verify scientific claims, numerical agreement, raster
readability or preview layout. Those remain manual checks.

Override the ceilings only for an explicit user limit or an agreed exception:

```bash
python /path/to/scientific-report-writing/scripts/check_report.py analysis.md \
  --max-words 8000 --max-displays 12 --json
```

## Export

The Markdown file is the maintained report. When a submission-style file is needed,
export a copy and leave it unmaintained:

```bash
pandoc analysis.md --resource-path=. -o analysis.docx
```

`pandoc` 3.6 is installed on the cluster. A PDF engine is not, so a PDF export needs
one installed first. An HTML export is useful only as a structural preview; it is not
the report.

## Anti-patterns

- A `.html` report or an HTML fragment inside Markdown.
- Base64 images or a single file that carries its figures.
- A Results section that follows the order of the analysis scripts.
- A "Current status" section in place of a result.
- Bullet-point findings where prose is expected.
- A Methods section that is only a link to the README.
- A caption that repeats the paragraph above it.
