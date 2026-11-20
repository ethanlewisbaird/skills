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

Pending the conversion of the three retained reports in stage 3. Each converted
report is checked with `check_report.py --json`; the report SHA256, word and display
counts, and the pass/fail result are recorded in that project's existing run record.

### Known limits

The checker does not verify scientific claims, numerical agreement with tables,
raster readability, figure panel content, heading anchors or VS Code preview layout.
A passing check means the mechanical contract holds, not that the report is correct.
