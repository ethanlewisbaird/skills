---
name: reference-cluster-representation
license: MIT
description: Assess how clusters from a fixed reference dataset are represented in a new query dataset, including why a named old cluster is absent or scattered. Check whether each label is defined in the matched reference scope, audit query attrition, validate transfer and marker concordance, compare matched composition, and separate merged, dispersed, depleted, low-confidence and undetected labels. Use when checking whether a new dataset reproduces reference populations or explaining a missing or split cluster; integration, differential expression, ancestry and cross-species mapping are separate workflows.
---

# Reference cluster representation

Ask, for every reference cluster: is it present, at what abundance, with what
evidence, and could it have been lost before the query was examined? A transferred
label is evidence about resemblance, not proof of identity. Cells are not
replicates; composition is descriptive unless the design has replicated units. It
prevents calling a label absent when it was never defined in the matched scope, or
when the query lost its cells before mapping.

## 1. Fix the comparison

Ethan decides these before any mapping:

- the reference object, label field and label set;
- the reference subsets (genotype, timepoint, condition, capture);
- the query object, cells and partition;
- the matched subset and the contrast subset;
- the verdict rules and what counts as absence;
- the biological unit (sample, pool, capture) and whether it is replicated.

Record the design in the analysis narrative. If condition and sample are the same
factor, say so; the assessment cannot separate them.

| Role | Object | Cells | Labels | Subsets |
|---|---|---|---|---|
| Reference | | | | |
| Query | | | | |
| Matched | | | | |
| Contrast | | | | |

Record the query cell budget and the retention path from upstream matrix to
working object; a label can be lost at either step.

Completion: every reference label has a stated n in each subset, every query
sample is named, the matched/contrast subsets and biological unit are explicit,
and every label has an expected query count from
`rr_expected_counts(predictions, reference, matched_group)`.

## 2. Prove the label can be lost

A label must be defined in the matched subset before the query can lack it. Test
that subset alone:

```r
scope <- rr_scope_adequacy(full_labels, matched, refit_labels)
```

One row per label gives full and matched n, matched-scope recall, purity, best
refit cluster and partner label. The statuses are `distinct`,
`merged_with_<partner>`, `fragmented`, `unstable` and `limited`. A label that
merges in the matched scope is `indistinct_in_scope`, never `not_detected`; its
query count describes the merged family. Use **CHOIR** `compareClusters()` where
the split itself is in question. A refit merge with a classifier split means the
signal exists but the partition does not recover it; report the merge and test a
finer partition first. Report accuracy and variance, not only the call.

Completion: one scope row per label with a stated partner for every merge.

## 3. Audit query loss

A label can disappear before mapping. Recover the retention path and score the
excluded fraction:

```r
scores <- rr_signature_scores(counts, markers)
attrition <- rr_attrition_check(scores, retained = retained_cells)
```

`enriched` means the excluded cells score higher than the retained cells for that
label's markers. It blocks `not_detected` and gives `unresolved_attrition`.
This is a gate, not a test: the excluded fraction is selected by the filters that
removed it.

Completion: a retention table and an attrition row for every label, with
`not_assessed` where no excluded cells exist.

## 4. Validate the reference and the transfer

- Keep the reference labels fixed for the main mapping; the Section 2 refit is diagnostic only.
- Use held-out reference samples, or existing validated folds, to get per-label
  precision and recall. A label with poor held-out precision is `unresolved`,
  never `absent`.
- Check that marker genes exist in the query feature universe without silent loss.
- A label whose marker panel does not reproduce in both reference samples is
  `unresolved_reference_definition`, not a query failure.

Completion: a label-level validation table with fold, n, precision, recall and
marker-panel consistency, and a stated rule for labels that fail.

## 5. Map the query

- Align feature identifiers and symbols explicitly; duplicate symbols are
  aggregated, never silently dropped.
- Use the saved reference model and the reference's normalization and covariate
  policy. If query covariates are recomputed, verify them against historical
  values on overlapping cells.
- Retain every label score plus top score, second score and margin.
- Assert unique cell IDs, aligned metadata and unchanged counts.

```r
source("scripts/reference_representation.R")
rr_check_design(reference, predictions)
```

Completion: one prediction row per query cell, finite scores, and a written
mapping contract.

## 6. Per-label representation

```r
repr <- rr_representation_table(predictions, reference, matched_group,
  markers = markers, counts = query_counts, cluster = query_cluster,
  expected = expected, scope = scope, attrition = attrition,
  definition = definition, discordance = discordance, split = split,
  rules = rules)
```

Each row reports reference and query counts, expected/observed, composition
difference, score and margin, marker concordance, query-cluster fate, scope and
attrition status, discordant markers and the verdict rule.

Completion: one row per reference label per query sample, no label missing, every
verdict traceable to its rule.

## 7. Query-cluster composition

```r
ct <- rr_cluster_crosstab(predictions, query_cluster)
status <- rr_query_cluster_status(predictions, query_cluster,
  markers = markers, counts = query_counts)
split <- rr_reference_label_split(predictions, query_cluster)
```

Report the query cluster by reference label table, row purity and dominant label.
Flag splits (one reference label spread across several query clusters) and merges
(one query cluster spanning several reference labels). `rr_query_cluster_status()`
labels each cluster `reference_dominated`, `mixed_reference`, `unresolved`,
`not_explained_by_reference` or `limited_cluster`;
`rr_reference_label_split()` labels each label `single_cluster`, `split`, `diffuse`
or `limited_reference`. These are diagnostic and do not change the per-label
verdicts; `not_explained_by_reference` is not a new state.

Completion: every query cluster has a status, every reference label has a split
status, and any merge or diffuse label is named.

## 8. Matched composition

```r
comp <- rr_composition(predictions, reference, matched_group = "flp",
  contrast_group = "gal")
```

Report Jensen-Shannon distance, Spearman rank correlation and per-label
differences between each query sample and the matched and contrast subsets. State
whether the matched genotype/condition is closer to its counterpart than to the
contrast. Report the finest matched subset first; pooling ages, timepoints or
captures can create an intermediate composition that looks like a match. With one
query sample per group this is descriptive, not a test; do not permute cells or
report cell-level p-values.

Completion: a table with both comparisons and one sentence on what the design can
and cannot support.

## 9. Verdicts

Record the rules before mapping; apply them in order, first match wins. Defaults
are not biological boundaries.

| Verdict | Rule |
|---|---|
| `limited_reference` | matched reference n < `min_reference_cells` |
| `unresolved_validation` | the label failed held-out validation |
| `indistinct_in_scope` | matched-scope status is `merged_with_<partner>` |
| `unresolved_reference_definition` | the label's own cross-sample marker panel is weak |
| `unresolved_attrition` | query cells are absent or scarce, and the excluded fraction is `enriched` |
| `not_detected` | no query cells; scope `distinct`; attrition not `enriched`; validation passed |
| `unresolved_low_confidence` | few query cells, score below floor, or marker fraction below gate |
| `state_altered` | score and n pass, but a marker detected in >= `ref_min` of matched reference cells is detected in <= `query_max` of the query's assigned cells |
| `composition_shifted` | representation supported, but the percentage-point difference >= `shift_pp` |
| `supported` | all gates pass |

Report threshold sensitivity for the score floor, marker fraction, shift and
matched-scope purity. A single threshold is not a biological boundary.

Completion: counts per verdict, a sensitivity table, and one row per label in the
representation table.

## Standard output: eleven figures

All eleven figures are standard output. Produce every one by default. If a figure
cannot be drawn, say which and why.

1. reference-label composition heatmap;
2. query-cluster crosstab heatmap;
3. reference projection;
4. query versus matched composition scatter;
5. composition difference dotplot;
6. validated-marker support dotplot;
7. query-cluster status scatter;
8. query-to-reference alluvial;
9. age-specific difference heatmap;
10. cell marker heatmap;
11. cell detection heatmap.

Plotting helpers and recipes are in
[references/figure_recipes.md](references/figure_recipes.md); the two cell
heatmaps are in [references/cell_figures.md](references/cell_figures.md). Cells are
not replicates; use original log-normalised RNA counts, not SCT residuals, and
record the downsampling seed. The missing-cluster branch adds an optional
label-fate panel in [references/missing_clusters.md](references/missing_clusters.md);
the fate table is the record.

Completion: all eleven files exist, open, and match the table values.

## 10. Report and hand over

Keep the representation table, crosstab, composition comparison, scope and
attrition tables, and eleven figures. In the narrative state the question,
matched comparator, evidence, verdicts and limitations.

State these limitations where they apply: transferred labels are not identity;
composition is not abundance; one sample per group is not replication; age,
timepoint, capture and ambient differences can drive composition; reference labels
have finite granularity; markers may overlap mapping features; scores are not
calibrated probabilities; an undetected label is not proven absent. A label that
merges in the matched scope cannot be counted as missing.

Related skills: sample structure before integration is `batch-effect-diagnostics`;
integration model choice is `scrna-integration`; within-state condition contrasts
are `single-cell-differential-expression`; ancestry is `cluster-lineage-tracing`;
cross-species work is `orthologue-coverage`.

## Validation

```bash
Rscript --vanilla tests/test_reference_representation.R
Rscript --vanilla tests/test_cell_figures.R
Rscript --vanilla tests/test_figure_recipes.R
```

The synthetic fixture has shared, shifted, low-confidence and absent labels, a
label merged in the matched scope, a label enriched in the excluded fraction, and
a marker-discordant label. It checks composition distance ordering, crosstab
purity, marker concordance, verdict precedence, duplicate-ID rejection and
alignment under shuffled reference order. This validates software behaviour, not a
biological conclusion.

Configuration scaffold: [assets/config_template.R](assets/config_template.R).
Design rules and formulas: [references/design.md](references/design.md).
Missing-cluster diagnostics and tool options:
[references/missing_clusters.md](references/missing_clusters.md).
