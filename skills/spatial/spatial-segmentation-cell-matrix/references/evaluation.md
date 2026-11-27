# Evaluation of assignments and matrices

Every number here is descriptive unless a design with biological replicates and a
pre-specified null says otherwise. Use one reference partition and one denominator
for all methods in a table.

## Denominator and capture

Two denominators answer different questions and must be labelled. On the Dec25
Xenium ROI there were 52,410,648 gene transcripts at QV ≥ 20, of which 38,614,722
were assigned to a Xenium default cell; the full experiment had 134,117,059.

```text
capture_of_roi_tx               = matched assigned transcripts / all ROI QV-passing gene transcripts
capture_of_reference_assigned   = matched assigned transcripts / reference-assigned transcripts
```

Use `capture_of_roi_tx` when asking how much of the detectable transcriptome the
method captured; use `capture_of_reference_assigned` when comparing boundary
agreement with the platform default. Report both absolute numbers and the
denominator name beside every fraction. Never mix the two in one ranking.
`evaluate_assignments.py` reports both. State the ROI area used for density; a
whole-slide bounding box is not the tissue area.

## Boundary agreement

For a method cell `m` and reference cell `r`, let `n(m,r)` be the number of shared
transcripts.

```text
purity(m)  = max_r n(m,r) / sum_r n(m,r)
recall(r)  = max_m n(m,r) / sum_m n(m,r)
```

Weighted purity is `sum_m max_r n(m,r) / total matched`; weighted recall is
`sum_r max_m n(m,r) / total matched`. The medians are over cells and answer a
different question when the distribution is skewed. Report both.

Split fraction: method cells with purity < 0.9. Merge fraction: reference cells
with recall < 0.9. These are descriptive cutoffs, not tests.

A nucleus-only method and a whole-cell reference are different targets. On the
Dec25 run, full-resolution Cellpose had median purity/recall 0.947/0.945 and
captured 86.5% of reference-assigned transcripts (63.8% of all ROI QV ≥ 20 gene
transcripts); Proseg captured 99% of its own input and had median purity 0.568
against the nuclear default. Neither number is an accuracy, and the two are not
interchangeable.

## Marker coherence

Build a row × gene count matrix over the shared reference genes, normalise each
row, and take the cosine to each reference profile. Estimate a null by permuting
gene labels within rows (20 permutations is enough for a 95th percentile) and
pooling the maximum cosine.

Report:

- median maximum cosine;
- null 95th percentile;
- fraction of rows above the null;
- median best-vs-second margin and fraction with margin > 0.05;
- the top label and its share among confident rows.

A high confident fraction with a tiny margin means the panel does not separate
the reference labels. On the Dec25 panel, sep24 labels had a median pairwise
cosine of 0.834 and FCA labels 0.291; marker margins were ~0.02. That is a
reference-separability limit, not a segmentation verdict.

## Mask and geometry QC

Report the mask label count, the number of labels ≤2 px, the retained cell count,
the median cell area and the per-cell transcript-count distribution. A mask can
have 188,508 labels but only 151,251 usable contours; dropping tiny labels is
reasonable but must be recorded. A median polygon area near 1 µm² indicates a
boundary conversion failure even when the assignment is intact.

## Reference partitions

| Reference | What it can support | What it cannot |
| --- | --- | --- |
| Platform default cells | count plausibility, capture, boundary agreement | whole-cell accuracy; the default is often nucleus-derived |
| Platform nuclei | nuclear-method agreement | whole-cell boundaries |
| Manual region | local boundary correctness | whole-ROI prevalence |
| Marker profiles | biological coherence, label separability | identity or purity |
| Segmentation-free regions | coverage and density | cell count or cell purity |

## Helper

`scripts/evaluate_assignments.py` takes a reference table, a method table, an
optional cells table and a method name; it writes one metric row. The reference
and method tables need unique `transcript_id` and a `cell_id`; unassigned values
are `""`, `UNASSIGNED` or `0`. Duplicate transcript IDs are an error, not a value
to average.

```bash
python scripts/evaluate_assignments.py \
  --reference inputs/xenium_default_roi_qv20.parquet \
  --method objects/cellpose_fullres/segmentation/transcripts.parquet \
  --cells objects/cellpose_fullres/segmentation/cells.parquet \
  --method-name cellpose_fullres \
  --out tables/segmentation_metrics.csv
```

The script reports cell-level counts, matched transcripts, capture, weighted and
median purity/recall, and split/merge fractions. It does not compute marker
coherence; that needs the reference profiles and is a separate analysis.
