# Worked examples

Three migrations carried out on 2026-11-23. Each was a live question inside a
larger directory that also held dormant work and, in one case, a vendored software
install. The shape was the same each time: classify, inventory, seed, version,
commit. The missing artifact was always the consolidated decision record; the
evidence already existed.

## Dec25 segmentation evaluation

`spatial_omics/Dec25_xenium_benchmark/segmentation_evaluation`

- **State:** live, early. Own Git repository, README carrying the question,
  `RUN_RECORD.md` at the question root, no `analysis.md`, no Markdown in `logs/`.
  A persistent worker and a `bidcell_pilot/` directory were active.
- **Seeded:** four decisions — the Xenium default as boundary reference, the
  sep24+FCA cell-typing reference, the BIDCell scale, and the control-column fix —
  plus a draft plan naming three open decisions without recommending any.
- **Found:** `.gitignore` excluded `logs/` wholesale, so the new record was
  invisible to Git; `tables/segmentation_metrics.csv` was an untracked accepted
  output; the run record was one multi-run file rather than one per run.
- **Left:** objects, inputs, the active pilot, and the run record's location.

## nanoCT normalisation and inference

`nanoCT/normalisation_and_inference`

- **State:** live, mid. Own repository, README with a current `## Status`,
  five dated run records in `logs/`, twelve numbered stage scripts, 1.6 GB of
  objects.
- **Seeded:** eight decisions, including cell QC, the two-layer normalisation
  design, estimation-first statistics, and the stability metric (kNN Jaccard
  rejected because a perfect three-cluster synthetic solution scores 0.03–0.29
  on it).
- **Found:** the README status already served as the plan, so no `logs/plan.md`
  was created and the record points at it; `tables/` and `figs/` are excluded from
  Git; the README's run-record index listed one of the five records.
- **Left:** objects, the uncommitted `code/04` edit the running session owned.

## TCGA fly tumour vs human glioma

`RNA_and_ATAC/analysis/TCGA_analysis`

- **State:** live, mature. Accepted `analysis.md` rendered from
  `code/analysis_template.md`, a 1,945-line README, four sub-efforts, 12 GB total.
- **Seeded:** seven decisions including the DIOPT ≥6 mapping policy, the uncentred
  comparison design, and one `blocked` item — the calibration nulls are still
  provisional defaults awaiting acceptance.
- **Found:** `logs/` was ignored wholesale; replacing it with `logs/*` un-ignored
  six nested sub-project log directories, which the anchored patterns fixed; a
  sub-project had just added its own decision table to its README, which was left
  in place and pointed at.
- **Left:** the report, its template, and the sub-project's active files.

## What the three have in common

- The classification decides everything: only live questions were touched, and
  the dormant siblings were left alone.
- Reconstruction came from contemporaneous records, never from memory. Where the
  record held no rejected option, the entry says "not recorded".
- Every migration found a version-control problem, and none of them was about the
  science.
- The work was consolidation, not restructuring: roughly 100 lines of record per
  project, no file moved.
