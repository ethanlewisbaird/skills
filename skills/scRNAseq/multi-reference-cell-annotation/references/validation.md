# Development validation

## 2026-12-07

### Functional test

`Rscript --vanilla tests/test_consensus.R` — all fixtures passed.

The synthetic fixture covers: modal consensus across three references, agreement
counts, an all-missing row, a tie, row-order invariance, cluster majority and
fraction strings, long-form fine/fraction parsing, rejection of a missing column,
ggplot return values for both figures, and palette overflow.

R 4.4.2, Matrix, ggplot2. The fixture uses data frames only, so the
persistent-analysis gate does not apply; no Slurm allocation was used.

### Activation cold-read

Three prompts that should trigger the skill:

1. "Annotate these tumour clusters against the Dillon, Marques and Nguyen
   references."
2. "The joint reference UMAP looks batch-separated; should I map per dataset?"
3. "Make the cluster-by-reference call heatmap and the consensus UMAP."

Three near-misses that should not trigger it:

1. "Cluster the accepted object at resolution 0.8." (QC/clustering)
2. "Compare Harmony and scVI for integration." (scrna-integration)
3. "Find markers for cluster 9." (differential expression)

### Real-data evidence

Project `SCENTINELsep25_mar26_int`, accepted query object 57,851 cells, 22
clusters. References: Dillon 98,884 cells, Marques 12,671, Michki 6,092, Nguyen
29,387 usable. Persistent sessions `scentinel-annotation-reference-r` (Slurm
47566) and `scentinel-annotation-nguyen-r` (50038).

- Overall iLISI: Harmony 1.14–1.44 depending on balancing and parameters.
- Within-label same-dataset fraction: Harmony 0.951, scVI 0.934. Both are far
  above the 0.8 decision threshold, so the joint embedding was rejected.
- Per-dataset calls split systematically: Dillon/Marques preferred `NB_typeI`,
  Michki preferred `INP`, Nguyen preferred `GMC`. The consensus heatmap and
  agreement UMAP are in `cell_states/annotation_reference/figs/`.
- The run produced the cluster x reference heatmap
  (`tumour_cluster_per_dataset_calls_heatmap_nguyen.jpeg`) and the query UMAP
  (`query_umap_per_dataset_consensus_nguyen.jpeg`).

The observed gotchas encoded in `references/methods.md` come from this run:
`normalization.method = NULL` rejection, `JoinLayers` on a merged object,
`Assay5` vs v4 counts access, the `ReadMtx` apostrophe, raster resolution and the
pandas string-dtype comparison.

### What this does not establish

The tests do not establish that any reference label is biologically correct, that
the region match is appropriate, or that the consensus is independent agreement.
They validate the helper logic and record the real-data workflow; the annotation
remains a reference-dependent set of evidence, and the accepted labels are
Ethan's decision.

### 2026-12-07 addendum

`pda_consensus` now returns the per-reference call columns alongside the
consensus, so the cluster-majority and UMAP helpers accept its output directly.
The synthetic test asserts the retained columns and still passes. The September
2024 object (43,777 cells, 16 clusters) was annotated unintegrated against
Dillon, Marques, Michki and Nguyen in session `scentinel-annotation-nguyen-r`
(Slurm 50038); the per-reference calls again split systematically (Dillon/Marques
`NB_typeI`, Michki `INP`, Nguyen `GMC`), and the consensus was `NB_typeI` for 12
of 16 clusters, `INP` for 7 and 10, `immature` for 13 and `glia` for 15.

## 2026-12-08

### Functional test

`Rscript --vanilla tests/test_consensus.R` and
`Rscript --vanilla tests/test_calibration.R` both pass from the skill root
(R 4.4.3; base, stats and ggplot2; data frames only, so no persistent
interpreter or Slurm job was used).

The calibration fixture covers: isotonic monotonicity and extremes, invariance to
input row order, ties and duplicate scores, all-correct and all-wrong clamping,
rejection of `NA` or length mismatch, applying a calibration table, a missing
reference, panel-score sign and group contrast, a zero-variance gene not diluting
a panel, rejection of a one-gene panel, key join under lexicographic order, and
rejection of duplicated and unmatched cluster keys.

### Real-data evidence

Project `SCENTINELsep25_mar26_int`, session `scentinel-annotation-nguyen-r`
(Slurm 50038), seed 42. Accepted query 57,851 cells (36,950 RNAi-only); September
2024 object 43,777 cells (22,876 tumour). Four references: Dillon 98,884,
Marques 12,671, Michki 4,009 type-II cells, Nguyen 29,387.

- Per-reference held-out accuracy: Dillon 0.90, Marques 0.96, Michki 0.89,
  Nguyen 0.95. Accuracy at score >= 0.5 was 0.90-0.97; below 0.5 it was 0.42-0.56.
- Precision at 0.7 was 0.71-0.80; at 0.8 it was 0.79-0.91. Ethan chose 0.7.
- Query at 0.7: 1.8% of tumour cells with no confident reference, 66% with at
  least three. sep24: 0.05% and 78%.
- Two defects were found and fixed during the revision. `isoreg` returns `yf` in
  sorted-score order while `x` stays in input order, which inverted early
  calibrations until a synthetic fixture caught it. The first sep24 marker table
  bound marker rows to clusters by position while the panel matrix was in
  lexicographic cluster order, shifting calls between clusters; the table was
  rebuilt with a key join, and the probe is now `pda_merge_by_cluster`.
- A zero-variance gene slotted into a panel mean as 0 diluted the score; the
  helper now drops unexpressed genes.

### Activation cold-read

Prompts that should trigger the skill:

1. "Annotate these tumour clusters against the Dillon, Marques, Michki and Nguyen
   references."
2. "Every transfer score is 0.97; how confident should I be in these calls?"
3. "Which query clusters have no open-set support, and are the region mismatches
   driving the calls?"

Near-misses that should not trigger it:

1. "Compare Harmony and scVI for integration." (scrna-integration)
2. "Find markers for cluster 9." (single-cell differential expression)
3. "Cluster the accepted object at resolution 0.8." (QC/clustering)

### What this does not establish

The synthetic tests validate helper logic and key joins, not biological labels.
Calibration measures consistency with each reference's own vocabulary, not whether
a tumour cell has a normal counterpart. The holdout is one random 80/20 split, so
small references carry sampling error, and no permuted-label null was run.

### 2026-12-08 — visualisation batch

Both SCENTINEL objects were run through the expanded figure set: the integrated
gal+RNAi query (57,851 cells; 36,950 tumour) and the September 2024 object (43,777
cells; 22,876 tumour), in session `scentinel-annotation-nguyen-r` (Slurm 50038).

- Reference distance was measured by projecting each object into each reference
  PCA with the reference gene means and standard deviations, then taking the
  nearest of a stratified 30,000-cell reference sample. Median minimum ratio was
  1.78 in the query and 1.68 in sep24; Marques was the most distant reference
  (median 2.75 in the query).
- Stability used three seeds and an 80% stratified reference subsample. Mean
  agreement with the full-reference call was Dillon 0.92, Marques 0.86, Michki
  0.94, Nguyen 0.96 in the query and 0.93, 0.89, 0.99, 0.96 in sep24.
- The panel-label concordance check confirmed the expected pairs
  (`mature neuron` 95% `stage_mature`, `Interneurons` 100%, `New-born neurons - 8`
  100% `stage_gmc`) and showed that most neuroblast calls have no panel above 0.5.
- One defect was fixed during the batch: a distance heatmap was initially plotted
  from per-cell values instead of per-cluster medians, and the composite figure
  titles collided. Both were corrected and the figures re-rendered.

What this does not establish: the projection is an approximation (missing genes
contribute zero), the baseline is measured in a 30,000-cell sample, three seeds
give coarse stability resolution, and distance is not biological novelty.
