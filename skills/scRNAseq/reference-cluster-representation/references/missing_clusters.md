# Missing, merged or scattered reference clusters

## The question

"Why is cluster 6 gone?" is not one question. The label may be too rare for the
query's cell budget, undefined in the matched reference scope, merged with a
neighbour, dispersed by the transfer, lost to query filtering, or genuinely
absent. Each explanation has different evidence and a different verdict. This
file orders the checks; the verdict rules are in [design.md](design.md).

A transferred label is not an identity. A missing label is not an absence. The
skill can rank explanations and name the one the evidence supports; it cannot
prove biological loss, and it cannot prove novelty.

## Six explanations

| Explanation | Signal | Discriminating evidence | Verdict |
|---|---|---|---|
| Rarity / cell budget | expected count below `min_cells` | matched-scope fraction x query cells | report the expectation; no absence claim |
| Undefined in matched scope | high recall, low purity in a matched refit | scope adequacy, CHOIR pair test | `indistinct_in_scope` |
| Query-cluster merge | one query cluster spans the label and a neighbour | crosstab purity, split status | diagnostic; not a per-label verdict |
| Transfer under-confidence | low top score or margin; wide conformal set | score floor, held-out confusion, conformal set size | `unresolved_low_confidence` |
| Query attrition | cells removed before mapping | retention path, excluded-fraction signature score | `unresolved_attrition` |
| Dataset separation | merged but unintegrated representation separates datasets | neighbour mixing before/after integration | **batch-effect-diagnostics**, **scrna-integration** |
| Composition shift | label present, frequency differs | matched composition, expected count | `composition_shifted` |

The first two are the ones usually missed. In the SCENTINEL May 2026 case, labels
6 and 8 were both gal-majority in the 2024 atlas and merged into one group when
only the flp samples were refitted. They were never two separable flp
populations, so "missing from NW" was the wrong question.

## Matched-scope adequacy

Test the matched subset alone. In a refit, a label with high recall and low
purity is a **merge**: its cells stay together but the boundary does not exist in
this scope. High purity with low recall is a **fragment**. Both are properties of
the reference, not the query.

**CHOIR** `compareClusters()` is the targeted test. It trains random-forest
classifiers on two provided cell sets and asks whether their labels are
predictable better than a permutation baseline. Run it within each matched
sample, so sample, age and capture are held constant. `min_connections = 0`
skips the adjacency gate and tests distinguishability directly.
`feature_set = "var"` with an explicit `var_features` vector keeps the test on a
defined feature set.

CHOIR answers "can a classifier tell these cells apart?" A refit answers "does
the clustering pipeline recover them as separate groups?" A split can be
statistically supported and still be a depth, cell-cycle or doublet axis; exclude
quality-correlated features and report the sensitivity. Report the mean accuracy
and its variance percentile, not only the merge/split call.

In the SCENTINEL flp reference, 6 vs 8 split in 2197 (mean accuracy 0.845) and
merged in 2199 (0.809, variance percentile 0.084), while 13 vs 14 split in both
(0.801 and 0.907). The 6/8 boundary is therefore sample-dependent, not a universal
merge. The 13/14 merge in the flp-only clustering refit is a resolution artefact:
the classifier separates the labels even though the graph does not. A refit merge
with a classifier split means "not recovered by this partition", not "not a
distinct state".

## Expected count

\[
E_{ks} = n_s \frac{n_k^{matched}}{n^{matched}}
\]

Report `E` and observed/expected beside every zero or near-zero query count. A
label expected at fewer than `min_cells` cells cannot support an absence claim.
The expectation assumes equal composition, capture and depth; it is a sampling
baseline, not an abundance test.

## Query attrition

Recover the upstream-to-working retention path. Score the excluded fraction with
`rr_signature_scores()` and compare it with the retained cells using
`rr_attrition_check()`. `enriched` blocks `not_detected`. This is a gate, not a
test. Report `not_assessed` when the excluded cells have no usable expression.

## Transfer uncertainty

Scores are anchor-weighted similarities, not calibrated probabilities. Two
checks are worth running:

1. **Held-out confusion.** Per-label precision and recall on a held-out sample.
   A label with poor precision is `unresolved`, never `absent`.
2. **Conformal set size.** Split-conformal calibration uses a labelled held-out
   fold: nonconformity \(1-p_{true}\), quantile at \(1-\alpha\), prediction set
   \(\{k : 1-p_k \le q\}\). Report coverage, mean set size and empty-set rate.

In the SCENTINEL flp folds (calibrate on one held-out sample, evaluate on the
other), marginal conformal at \(\alpha = 0.1\) gave coverage 0.879 and 0.917
against a nominal 0.9, mean set sizes 3.42 and 3.60, and no empty sets. Top-1
accuracy was 0.51-0.54. At \(\alpha = 0.05\) the finite-sample quantile hit 1 and
every set contained all 16 labels. Class-conditional (Mondrian) calibration gave
coverage 0.61-0.68 because several labels have few calibration cells.

Reading: the scores support **sets of three to four plausible labels**, not point
identities. The sets are too wide to call a label absent, and empty-set rejection
did not occur at a usable calibration size. Use conformal sets as a calibrated
uncertainty display, not as a presence/absence gate. `scConform` implements the
same framework with APS/RAPS and ontology-aware sets; it requires a Bioconductor
branch newer than the R 4.4 environment used here, so the pilot used the split
implementation above.

## Reference definition

A label can be weakly defined. Check:

- marker-panel consistency in both reference samples (the fraction of candidate
  markers that reproduce);
- per-gene discordance: a marker detected in at least `ref_min` of matched
  reference cells and at most `query_max` of the query's assigned cells;
- label granularity: a broad state that shares markers with several neighbours.

A weak panel is `unresolved_reference_definition`, not a query failure. A single
strong discordance with an otherwise supported program is `state_altered`.

## Tool options

| Tool | Adds | Use when | Caveat |
|---|---|---|---|
| **CHOIR** 0.3.0 (Nat Genet 2025) | permutation-tested pair split, `compareClusters()` | a named split is in question | statistical distinguishability is not biology; exclude depth/cell-cycle features |
| **ClustAssess** 1.2.0 (CRAN) | element-centric consistency, PAC, seed/resolution stability | rule out seed instability and identify cells that never co-cluster | algorithmic stability only: a label can be highly seed-stable and still merge in the matched scope |
| **scConform** (Bioinformatics 2025) | conformal prediction sets, OOD/empty-set rejection | calibrated transfer uncertainty | exchangeability fails under dataset shift; needs a held-out calibration fold |
| **scPoli** (Nat Methods 2023) | prototype distance and unknown-cell score | replacing the anchor model with an open-world model | model-class change; not a drop-in |
| **popV** (Nat Genet 2024) | eight-annotator consensus | method-agreement reporting at scale | heavy; consensus is not a presence test |
| **scHPL / treeArches** (Nat Commun 2021/2023) | one-to-one, merge, split and new-population relations | multiple labelled references and a hierarchy | needs aligned embeddings; not for one fixed reference |
| **scCAD** (Nat Commun 2024) | reference-free rare-population detection | a `not_explained_by_reference` cluster needs a novelty check | detects rare populations, not old-label loss; abundance-sensitive |

A rare-cell detector is not a substitute for the matched-scope check. In the 2026
benchmark, aKNNO and RareQ led; no single method dominated, so the choice belongs
with Ethan, not the skill.

## Worked example: SCENTINEL May 2026

The 2024 atlas had 43,777 cells and 16 labels; the matched flp subset had 22,876.
NW was one 3,050-cell pool of unknown age. Direct transfer gave 11 = 45 cells,
6 = 6, 8 = 42, 7 = 216 and 14 = 590; the flp-expected counts were 43, 112, 101,
157 and 29.

- **11** was present at the expected frequency, with 20/20 markers enriched and
  82% of its cells in one NW cluster. Not absent.
- **6 and 8** were gal-majority (66% and 60%) and merged in flp-only refits
  (recall 0.96/0.95, purity 0.47/0.41). CHOIR split them in 2197 but merged them
  in 2199, so the boundary is sample-dependent. The combined program was present
  in NW (23 qualified 6/8-like cells, E(spl)/dpn/wor); the boundary was not.
- **7** was present but marker-discordant: cas was enriched, Sp1 was detected in
  3/360 candidates against 73-83% of reference-7 cells.
- **14** was diffuse: 590 assignments across 17 of 20 NW clusters, 28% maximum,
  and its own panel reproduced for only 10/20 markers. A 44-cell core had better
  support. This is a weak reference definition plus a broad query similarity, not
  a missing population.

ClustAssess on 20 seeds at resolution 1 gave high per-cell consistency for 6/8
(mean 0.94-0.96) and 13/14 (0.89-0.95). The partition is seed-stable. The 6/8
failure is therefore sample composition and scope, not seed randomness. This is
the direct answer to "check stability and see whether the less stable clusters
disappear": stability does not rank-order with query recovery.

## Label-fate panel (optional)

The representation table is the record. When a visual summary helps, plot one
row per label per query sample:

```r
fate <- repr
fate$scope_status[is.na(fate$scope_status)] <- "not_assessed"
ggplot2::ggplot(fate, ggplot2::aes(obs_exp, label,
    colour = scope_status, size = query_n)) +
  ggplot2::geom_vline(xintercept = 1, linetype = 2, colour = "grey50") +
  ggplot2::geom_point() +
  ggplot2::scale_x_log10() +
  ggplot2::facet_wrap(~query_sample) +
  ggplot2::theme_bw(base_size = 11) +
  ggplot2::labs(x = "Observed / expected query cells (log scale)",
    y = "Reference label", colour = "Matched-scope status", size = "Query cells")
```

Read it with the fate table: a low ratio is a representation signal, not an
absence call; a merged status explains a low ratio without a query loss.

## What remains unanswered

- Biological absence. The query cell budget and the reference label's scope
  bound what can be claimed.
- Novelty. `not_explained_by_reference` is a flag; a new state needs marker
  coherence, separation from reference cells and an independent comparison.
- Ancestry. A correspondence is not a lineage; use `cluster-lineage-tracing`.
- Genotype effects on abundance. One pool per group is not replication; use
  `single-cell-differential-expression` with replicated units.
