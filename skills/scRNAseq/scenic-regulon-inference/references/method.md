# Method detail

## Input matrix

pySCENIC expects a genes × cells matrix. Use the log-normalized expression
layer, not raw counts. For Seurat objects, `GetAssayData(object, assay = "RNA",
layer = "data")` is the log-normalized layer in Seurat 5; `slot = "data"` is the
deprecated spelling. Drop genes with zero total expression and assert unique
gene and cell names. A dense MatrixMarket export plus a Python `loompy` build
avoids a large in-R dense conversion; `loompy.create` accepts a scipy sparse
matrix.

The loom's column attributes carry cell identity and the metadata needed later
(sample, batch, condition, cluster, source role). Row attributes carry the gene
symbols.

## GRNBoost2

`pyscenic grn --method grnboost2 --num_workers N --seed S --sparse --output
adjacencies.tsv expression.loom tfs.txt`

`--seed` makes the regressor reproducible; dask scheduling can still change
floating-point details, so use several independent seeds and treat the
agreement as the stability estimate. Runtime scales roughly with the number of
cells and the number of genes; a 2,200-cell pilot took 48 minutes on 8 workers
and a 57,851-cell run took 20–22 hours on 24 workers. Peak memory was 2.0 GB for
the pilot and 5.8–6.8 GB for the full runs.

## cisTarget

`pyscenic ctx --annotations_fname motifs.tbl --expression_mtx_fname
expression.loom --output ctx.csv --mask_dropouts --num_workers N --all_modules
adjacencies.tsv rankings.feather`

- `--mask_dropouts` masks zero expression in either the TF or the target when
  building modules; it is appropriate for sparse droplet data.
- `--all_modules` keeps activating and repressing regulons. It does not mean
  "modules without a TF".
- NES threshold 3.0, AUC threshold 0.05, rank threshold 5,000 and minimum
  module size 20 are the pySCENIC defaults. With fewer than 5,000 genes in the
  loom, the rank threshold cannot bind.
- The ctx CSV has three header rows. Data columns are TF, MotifID, AUC, NES,
  MotifSimilarityQvalue, OrthologousIdentity, Annotation, Context, TargetGenes,
  RankAtMax. `Context` contains `activating` or `repressing`; `TargetGenes` is a
  Python list of `(gene, weight)` tuples.

## Consensus

For each run, merge rows with the same (TF, sign) by taking the union of their
target genes. A unit is the (TF, sign, target set) triple across runs.

- Keep a unit present in at least `min_runs` of `n` runs (default 3 of 5).
- For a kept unit, a target must appear in at least half of the runs containing
  that unit, with a minimum of two runs.
- Keep the consensus set only if it has at least `min_targets` targets (default
  10).
- Report the run count, target count and median pairwise Jaccard similarity of
  the target sets across the runs containing the unit.
- A stringent set uses all runs and at least 20 targets. Report it separately;
  it is not the same claim as the looser set.
- Never average AUC by TF name across runs with different target sets; the mean
  is not a regulon.

`scripts/consensus_regulons.py` implements this and writes a GMT, an annotated
table, a support table and a summary.

## AUCell

`pyscenic aucell --output auc_mtx.csv --num_workers N --seed 42
--rank_threshold 5000 --auc_threshold 0.05 expression.loom regulons.gmt`

The AUC threshold is the fraction of the ranked gene list used to calculate the
AUC (default 5%). Keep the result as a cells × regulons matrix; do not put it in
a Seurat `counts` slot.

## Regulon specificity score

For each cell, rank the regulons by AUC (1 = highest; ties by minimum rank). For
cluster `c` and regulon `j`, let `P` be the normalized histogram of the ranks of
regulon `j` across cells in `c`, and `Q` the uniform distribution over the
number of regulons. Then

```
M  = (P + Q) / 2
JS = 0.5 * sum(P * log2(P / M)) + 0.5 * sum(Q * log2(Q / M))
RSS = 1 - sqrt(JS)
```

Report mean AUC per cluster and its z-score across clusters alongside RSS. RSS
is high when a regulon ranks near the top in a cluster; a broad regulon that is
slightly high everywhere can still score moderately.

## Negative controls

- **Permuted expression.** Shuffle each gene's values independently across
  cells. Marginals are preserved; co-expression is destroyed. Run the same
  number of seeds and the same consensus rule.
- **Shuffled adjacency.** Permute the target labels within each TF in a real
  adjacency table, keeping each TF's out-degree, then re-run cisTarget on the
  real expression. This isolates the enrichment step and is much cheaper than a
  second GRN.
- Compare the real and null consensus at every candidate threshold. The null
  count is the false-positive floor. A threshold that admits many null regulons
  is not a high-confidence set.
- A single permuted run is not enough to estimate the consensus floor; the
  stable part of a random run can still be noise.

## Worked example

The SCENTINEL September 2025 / March 2026 run used the accepted
`gal_reference_rpca` object (57,851 cells × 10,147 genes), 695 TFs present,
five seeds 42–46, 24 workers and the dm6 v10nr database. The consensus at ≥3/5
and ≥10 targets gave 60 regulons, all activating; 32 passed 5/5 and ≥20 targets.
The five-run permuted pilot gave 65 regulons at 3/5/10 and 5 at 5/5/20. The
report and hashes are in the project's `pyscenic/analysis.md` and
`pyscenic/logs/run_record.md`.
