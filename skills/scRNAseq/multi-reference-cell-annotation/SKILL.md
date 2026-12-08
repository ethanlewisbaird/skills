---
name: multi-reference-cell-annotation
license: MIT
description: Annotate a query dataset against several labelled references when a joint atlas may be batch-confounded. Diagnose within-label dataset mixing, choose joint or per-dataset mapping, transfer each reference's own published labels, then calibrate transfer scores on held-out reference cells and flag cells that no reference supports. Report per-cluster label entropy, reference region and label provenance. Use when annotating tumour or query clusters with multiple wild-type references, auditing reference-specific calls, or deciding which calls are open-set; QC, integration-model choice, differential expression and label curation are separate workflows.
---

# Multi-reference cell annotation

Annotate a query against several labelled references and report what each
supports. Products: a per-reference call table with calibrated confidence, a per-cluster
table of fractions, entropy, provenance and region, and figures. Ethan chooses the reference set, ontology, route, consensus, confidence
target and validation. The skill prevents calling a batch-separated atlas usable,
a correlated vote agreement, or a similarity score a probability.

## Gates

- Object-loading stages run in a verified persistent interpreter; record its
  session name and Slurm job. The bundled R helpers and tests load no research
  objects and are file utilities.
- A label is evidence, not identity. Use the reference's own published label. Do
  not invent a harmonised cell type unless Ethan approves that ontology, and carry
  `published-ident`, `paper-figure`, `paper-score` or `derived-broad` provenance.
- A failed worker, missing reference or unreadable label column stops the stage.
  Do not replace it with a one-shot `Rscript` or a silently relabelled object.

## 1. Fix inputs and audit labels

Record one row per reference: path, label field, cells, region, stage, label
source, provenance, and any subsetting rule with cells kept and dropped. Record
the query object, partition, cells and biological unit. Check the label column
first: references carry an `Idents` vector, a figure-derived table, or module
scores rather than a label column.

| Reference | Cells | Label field | Source | Region / stage |
|---|---:|---|---|---|
| | | | | |

Keep the published label as the analysis column. A broad fallback label is
acceptable when the paper does not name those cells, but mark it `derived-broad`
and report how many cells use it. A score-based reference needs an explicit argmax
and a score floor; record both.

Completion: every reference and the query has a row, every cell has a label and a
provenance value, and every subsetting rule states the cells kept and dropped.

## 2. Diagnose joint mixing

Map or embed the references together once. Compute overall iLISI, balanced iLISI,
and the within-label same-dataset neighbour fraction (formulas in
[methods](references/methods.md)). Overall iLISI is confounded by dataset size and
composition; the within-label fraction is the decision metric.

| Pattern | Reading |
|---|---|
| within-label fraction near 1, balanced or not | batch effect; a joint atlas is not usable |
| within-label fraction low, overall low | composition difference; a joint atlas may be usable |
| fraction falls after balancing | size-driven; recheck the balanced reference |

Completion: a metrics table with the three numbers and the k used, saved with the
embedding plotted.

## 3. Choose the route

The route is Ethan's decision. Present the evidence and two options:

- **Joint reference:** one pooled label space, usable only when within-label
  mixing is acceptable and the ontology is harmonised.
- **Per-dataset mapping:** each reference keeps its own manifold and vocabulary;
  the query is mapped to each and the calls are reported side by side.

Per-dataset mapping does not require a consensus. Prefer reporting each
reference's call unless Ethan approves a shared vocabulary, because a consensus
forces different papers' labels into one word. Test a stronger integration (for
example scVI) once and record its within-label fraction; a method that improves
overall mixing while leaving within-label mixing near 1 has not fixed the batch.

Completion: a decision entry naming the route, the metric values and the route
rejected.

## 4. Map each reference

Run one reference at a time. Normalise it, select variable features, compute a
PCA, and transfer with Seurat anchors using `normalization.method = 'LogNormalize'`.
Keep one row per query cell and one call plus one score column per reference.

```r
source('scripts/per_dataset_annotation.R')
calls <- pda_map_reference(reference = ref_dillon, query = query,
                           label_col = 'paper_label')
```

Subset a reference only for a stated author criterion (for example type-II cells
with an author score floor); restriction can remove cells that would have
supported a call. Record the variable features shared with the query: selecting
independently per dataset leaves 1,600-2,200 shared genes in practice.

Completion: a wide table with `cell`, one call and one score per reference, no
duplicated cell IDs, and the reference sizes after subsetting.

## 5. Report per-reference calls and heterogeneity

For each cluster and reference, report the modal label, its within-cluster
fraction and the label entropy. Flag a cluster as mixed when several references
have a low top fraction; do not hide a split call behind one modal label. Keep the
reporting denominator identical across tables (for a tumour analysis, tumour cells
only, not the gal control).

| Column | Meaning |
|---|---|
| `*_label`, `*_fraction` | modal call and its share of the cluster |
| `*_entropy` | Shannon entropy of the reference's labels in the cluster |
| `*_provenance`, `*_region` | label source and reference region |
| `mean_top_fraction` | mean share of the modal label across references |

Completion: a cluster table with label, fraction and entropy for every reference,
plus provenance and region, and a written list of mixed clusters.

## 6. Calibrate and flag open-set cells

A transfer score is a similarity score, not a probability. Fit a per-reference
isotonic curve of observed accuracy against score on held-out reference cells,
then apply it to every query call. Design, implementation and interpretation are
in [calibration](references/calibration.md).

```r
source('scripts/calibration.R')
f <- pda_iso(holdout$score, holdout$correct)   # per reference
p <- pda_calibrate(calls$Dillon_score, 'Dillon', holdout)
```

Hold out a stratified 20% of each reference (at least five cells per label), map
those cells back to the remaining 80%, and keep the score/correct pairs. A
reference counts as confident at a calibrated precision target that Ethan sets;
record the target and the accuracy it implies. A cell is `uncertain` when no
reference reaches it. The support count is a count of confident references, not a
joint probability and not cross-vocabulary agreement.

Completion: a calibration table, a per-cell calibrated table and a run record
stating the holdout design, target and implied accuracy.

## 7. Cross-check with query-side panels

Score marker panels on the query itself and compare with the transferred call.
Scale each gene across cells, average within panel, then average per cluster, so
0 is the dataset average (`pda_panel_scores`). Report `none` when no panel exceeds
0.5: that means no enrichment relative to this dataset, not absence of the
programme. Panels often share genes between stages, so a top panel is a ranking,
not a definitive stage call. A confident transfer with no panel support is a
discordance to report, not to explain away.

Completion: a cluster-by-panel score table and a written list of agreements and
discordances.

## 8. Visualise

Use the house style from **single-cell-plot-style**. The minimum set is the
cluster-by-reference calls, label entropy, calibrated support, calibrated
precision and support on the query UMAP (do not refit), the best-supported
reference by region, provenance, and the query-side panel scores. Add
per-reference label maps, distance-to-reference novelty, panel dotplots,
panel-label concordance and a subsampling-stability heatmap when the claim
depends on them. Conventions are in [methods](references/methods.md#figure-construction).

```r
pda_merge_by_cluster(cluster_table, marker_table)   # never bind by position
```

Join cluster tables by key with `pda_merge_by_cluster`; a lexicographic order
(0, 1, 10, 11, 2) shifts rows when annotation is bound by position.

Completion: 300 dpi JPEGs, plot-ready CSVs, and captions naming the denominator,
the calibration target and the panel threshold.

## Validation

Run `Rscript --vanilla tests/test_consensus.R` and
`Rscript --vanilla tests/test_calibration.R` from the skill root. On the real run,
compare a marker row with its cluster to confirm the key join.

Report stable calls separately from reference-dependent and unresolved calls.
Do not adopt a fine label as shared unless its markers are concordant across the
references that support it. Record the run in
[validation](references/validation.md) when the skill changes.

Completion: both tests pass from a clean shell, and the record names the held-out
unit, per-reference accuracy, the open-set fraction and every unresolved label.

## Decision request

1. **Reference set and region match.** Which references, and is each region
   (central brain, optic lobe, VNC) appropriate for the query?
2. **Label ontology.** Each reference's own labels, or an approved harmonised
   vocabulary? If harmonised, which fine labels are comparable?
3. **Route and consensus.** Joint or per-dataset, and is a consensus wanted?
4. **Reference subsetting.** Any author-defined restriction and score floor?
5. **Confidence target.** Which calibrated precision counts as confident, given
   the accuracy it implies?
6. **Panel threshold.** What counts as marker support, and are `none` calls
   reported as unresolved?
7. **Validation design.** Which held-out unit, and what marker or region evidence
   counts as support?

Each choice changes the labels downstream. Continue only independent work whose
result does not depend on the answer.

## Limits

- Calibration measures internal consistency with the reference's own labels, not
  biological truth. A broad reference can be confidently wrong about a tumour.
- Holdout calibration uses a smaller reference than the query does, so the query
  estimate is, if anything, slightly conservative.
- The support count is not cross-vocabulary agreement; two references can be
  confident and still disagree.
- Region mismatch (VNC or optic lobe against a brain tumour) can dominate the
  nearest call; report its share.
- The synthetic tests check helper logic, not the biology.
