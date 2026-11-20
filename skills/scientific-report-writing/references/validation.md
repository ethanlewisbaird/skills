# Validation record

## 2026-11-20 — Markdown checker and skill rewrite

Scope: the rewritten `scientific-report-writing` skill and its Markdown checker.
Environment: Python 3.12 (standard library only), VS Code 1.143.1, pandoc 3.6.3.
No research object is loaded; the checker and fixtures are file utilities.

### Synthetic fixtures

```bash
cd skills/scientific-report-writing/scripts
python3 test_check_report.py
```

Result: 14 tests passed. Fixtures cover:

- one H1 and the four required sections, including missing, duplicated and
  out-of-order sections and an empty section;
- word ceilings and overrides, with reference and fenced-code exclusions;
- display ceilings and overrides;
- figure captions, including missing caption, wrong number, empty alt text, two
  images on one line and a missing image file;
- figure citations in Results, including an uncited figure, a citation without a
  figure, a citation outside Results and out-of-order citations;
- table captions above and below the table;
- local images and links, relative Markdown anchors, external links, missing
  targets and file URLs;
- HTML tags, base64 data URIs and unresolved placeholders;
- YAML front matter and fenced headings ignored;
- read-only CLI behaviour and JSON exit status.

The checker is deterministic, offline and read-only. `--json` records counts,
findings and the report and checker SHA256s.

### Activation prompts

Read cold against the description:

| Prompt | Expected | Result |
| --- | --- | --- |
| "Turn the May QC analysis into a paper-style report with Results and Methods." | Trigger | Triggered |
| "Restructure this analysis narrative into Results and a Methods section." | Trigger | Triggered |
| "Check that every figure in analysis.md is cited and Methods matches Results." | Trigger | Triggered |
| "Write a cover letter for this manuscript." | No trigger | Excluded as manuscript submission |
| "Run differential expression for treated versus control." | No trigger | Excluded as analysis |
| "Create a run record for this Slurm job." | No trigger | Excluded as technical record |

### Real-report evidence

Three retained reports were converted and checked on 2026-11-20:

| Report | Result | Words | Figures | Tables | Displays | Commit |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| May QC | PASS | 2,601 | 5 | 3 | 8 | `05cf578` |
| May reference | PASS | 2,552 | 4 | 0 | 4 | `0c85614` |
| TCGA comparison | PASS | 3,874 | 3 | 2 | 5 | `e0b613d` |

The May reference report's four base64-embedded images were matched byte-for-byte
to canonical source files before linking; the 27.8 MB HTML was replaced by the
4-figure Markdown report. The May QC and TCGA generators now emit Markdown and run
the checker, and the May reference generator was converted from HTML to Markdown.
Numerical statements were checked against the retained tables. Re-inspected
figures included the joint-group UMAP, the 7/14 marker panel, the family-abundance
heatmap and the SAMap state-weight panel; earlier visual checks of the remaining
figures remain valid because the images were unchanged. The checker did not verify
the scientific claims or the VS Code preview layout.

### Known limits

The checker does not verify scientific claims, numerical agreement with tables,
raster readability, figure panel content, heading anchors or VS Code preview layout.
A passing check means the mechanical contract holds, not that the report is correct.
