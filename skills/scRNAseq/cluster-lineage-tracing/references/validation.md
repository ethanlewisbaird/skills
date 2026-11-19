# Development validation

## 2026-11-19

### Functional test

`Rscript --vanilla tests/test_lineage_audit.R` — all fixtures passed.

The fixtures cover: a separated pair (silhouette above 0.7, kNN mixing below
0.05), an overlapping pair (silhouette below 0.2, mixing above 0.3), a directed
chain (positive `D`), a reversed chain (negative `D`), a symmetric graph
(`D` indistinguishable from zero), two agreeing samples, one reversed sample,
a bridge with elevated doublet scores, label identity and a 1/3 Jaccard case,
shuffled cell order invariance, and rejection of NA labels, empty labels,
unknown clusters, length mismatch and a non-square transition matrix.

R 4.4.2 with Matrix and RANN. The test uses synthetic matrices only, so the
persistent-analysis gate does not apply; no Slurm allocation was used.

### Real-data evidence

Project `SCENTINELsep25_mar26_int`, accepted gal-reference object (57,851 cells,
10,147 genes, 22 clusters, reduction `rpca`). Persistent session
`scentinel-lineage-r`, Slurm job 46638, R 4.4.2, Seurat 5.3.0.

- Partition audit on four pairs: silhouette 0.14–0.19 and kNN mixing 1.2–5.7%.
  The pairs are locally separable and globally overlapping.
- Doublet bridge: not assessable. `upstream_singlet_call` is `singlet` for all
  57,851 cells, so bridge enrichment cannot be estimated from the accepted object.
- Cross-resolution Jaccard ranged from 0.14 to 0.96. This measured split and
  merge, and was replaced in the skill by a resampling-at-one-resolution rule.
- The first topology run divided cluster-pair totals by k rather than by cells
  times k, which inflated every edge by the source cluster size. The corrected
  per-cell fractions were nearly symmetric, so the apparent reversal came from the
  normalisation rather than from biology. This is the observation behind the
  normalisation order in the size-bias section.
- A random-mixing lift (symmetrised edges over `2 * k * n_a * n_b / N`) placed one
  pair at 1.08 and every other tested pair below 1. The global null understates
  expected cross-cluster edges on a manifold, so the lift ranks depletion rather
  than testing ancestry.
- Cell-cycle phase was absent from the accepted object, so the cycling-versus-
  quiescent hypothesis could not be tested. This produced the not-assessable rule.
- The upstream cluster of the calibration edge had two similarly strong
  neighbours, so the proposed chain passed through a junction rather than a
  sequence.
- Kinetics: unavailable. The object stores counts and data only, and a prior
  loom-based run on the parent atlas retained 31 steady-state velocity genes of
  2,902 fitted and 5 dynamical.

The audit reached the L2 ceiling and no direction-bearing model was fitted,
because no evidence tier could orient the edge.

### Known limits

- The fixtures test software behaviour on small synthetic matrices. They do not
  establish that any real dataset contains a recoverable direction.
- `lt_pair_geometry` and `lt_bridge_doublets` subsample above 4,000 cells per
  pair; the silhouette and bridge fractions are estimates at that point.
- `lt_cluster_flow` aggregates whatever transition matrix it is given. It cannot
  tell a velocity transition matrix from a kNN affinity graph, and an undirected
  graph returns `D` near zero by construction.
- The per-sample check is a sign count, not a test. Two samples produce
  agreement 0.5 or 1.0 and nothing in between that is interpretable.
- The gene hold-out was not exercised on real data. The anchor set was six genes
  among 2,000 variable features, and the audit showed the influence is negligible,
  so the control was replaced by the influence check.
- No fixture covers more than three clusters, a branch with two candidate
  ancestors, or a transition matrix with absorbing states.
