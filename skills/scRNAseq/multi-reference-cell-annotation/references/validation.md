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
