---
name: multi-reference-cell-annotation
license: MIT
description: Annotate a query dataset against several labelled references when a joint atlas may be batch-confounded. Diagnose overall versus within-label dataset mixing, choose joint or per-dataset mapping, transfer labels per reference, and report a consensus with per-dataset agreement rather than one vote. Includes R helpers for the cluster-by-reference call heatmap and the UMAP of consensus and agreement. Use when annotating tumour/query clusters with multiple wild-type references, comparing reference-specific calls, or visualising per-dataset consensus; QC, integration-model choice, differential expression and label curation are separate workflows.
---

# Multi-reference cell annotation

Annotate a query against several labelled references and report where the
references agree. The product is a per-reference call table, a consensus with an
agreement count, a cluster-by-reference heatmap and a query UMAP of consensus and
agreement. Ethan chooses the reference set, the label ontology, the joint versus
per-dataset route, the tie rule and the validation design. The skill prevents two
failures: reporting a joint-reference label as biology when the datasets separate
within labels, and reporting a per-dataset majority as independent agreement when
the references disagree systematically.

## Gates

- Object-loading stages run in a verified persistent interpreter; record its
  session name and Slurm job. The bundled R helper and its tests load no research
  objects and are file utilities.
- A label is evidence, not identity. Do not invent a cell type that the reference
  did not define; carry `published`, `derived-marker` or `unresolved` provenance.
- A failed worker, missing reference or unreadable label column stops the stage.
  Do not replace it with a one-shot `Rscript` or a silently relabelled object.

## 1. Fix the inputs and the ontology

Record one row per reference: object path, label column, region, developmental
stage, cell count, label source and whether the region matches the query. Record
the query object, partition, cells and biological unit (sample or pool). Write
the coarse ontology and the fine labels that map into it; keep the fine label as
a separate column.

| Reference | Cells | Label field | Region / stage | Provenance |
|---|---:|---|---|---|
| | | | | |

Completion: every reference and the query has a row, every fine label has a
coarse parent, and every region/stage match or mismatch is stated.

## 2. Audit the labels

Reference objects often carry clusters but not published cell types. Check the
label column first; if it is absent, use the paper's annotation or derive the
label from markers and mark it `derived-marker`. Keep `unresolved` as a value
rather than forcing a name. Harmonise the label vocabulary before comparing
references; the same word can mean different states in two datasets.

Completion: a label-provenance table with no blank cell-type field, and an
explicit list of labels that remain unresolved.

## 3. Diagnose joint mixing

Map or embed the references together once. Compute three numbers:

- overall iLISI over the dataset labels;
- balanced iLISI after equalising cells per dataset;
- the **within-label same-dataset neighbour fraction**: for each label present
  in two or more datasets, the fraction of a cell's k nearest neighbours from its
  own dataset.

Overall iLISI is confounded by dataset size and by genuine composition
differences. The within-label fraction is the decision metric: high values mean
the datasets remain separate even inside a shared label.

| Pattern | Reading |
|---|---|
| within-label fraction near 1, balanced or not | dataset/batch effect; joint atlas is not usable |
| within-label fraction low, overall low | composition difference; joint atlas may be usable |
| within-label fraction falls after balancing | size-driven; recheck the balanced reference |

Completion: a metrics table with the three numbers and the k used, saved with the
embedding used for the plot.

## 4. Choose the route

The route is Ethan's decision. Present the evidence and two options:

- **Joint reference:** usable when within-label mixing is acceptable and the
  label vocabulary is harmonised. It pools evidence and gives one label space.
- **Per-dataset mapping:** use when the joint embedding remains dataset-separated.
  Each reference keeps its own manifold; the query is mapped to each and the
  calls are combined.

A stronger integration may be tested first (for example scVI), but record its
within-label fraction. A method that improves overall mixing while leaving
within-label mixing near 1 has not fixed the batch. Do not tune forever; stop
when the within-label metric stops improving.

Completion: a decision entry naming the route, the metric values and the route
that was rejected.

## 5. Map each reference

Run one reference at a time. Normalise it, select variable features, compute a
PCA, and transfer the label to the query with Seurat anchors. Use
`normalization.method = 'LogNormalize'`; the anchor function rejects `NULL`.
Keep one row per query cell and one call column per reference.

```r
source('scripts/per_dataset_annotation.R')
calls <- pda_map_reference(reference = ref_nguyen, query = query,
                           label_col = 'refined_label')
```

Completion: a cell-level table with `cell`, one call and one score column per
reference, and no duplicated cell IDs.

## 6. Build the consensus

Combine the per-reference calls into the modal fine label, map it to the coarse
label, and count how many references agree. Record the tie rule. Compute the
per-cluster majority and fraction for every reference.

```r
cell_cons <- pda_consensus(calls_wide, c('Dillon', 'Marques', 'Michki', 'Nguyen'),
                           coarse_map = coarse_map)
cluster_maj <- pda_cluster_majorities(cell_cons, 'cluster',
                                      c('Dillon', 'Marques', 'Michki', 'Nguyen'))
```

The consensus is a vote among reference-specific vocabularies and biases, not
independent biological agreement. Report the agreement count and the per-reference
calls beside it.

Completion: a cell-level consensus table and a cluster-level majority table, both
with the agreement count or fraction.

## 7. Visualise the calls

Use the house categorical style from **single-cell-plot-style**. Produce:

1. a cluster-by-reference call heatmap: rows are clusters in numeric order,
   columns are references plus the consensus, fill is the coarse call, and the
   tile text is the fine call plus its within-cluster fraction;
2. a query UMAP with two panels: the per-dataset consensus and the number of
   references agreeing. Keep the query's accepted UMAP coordinates; do not
   refit them for the figure.

```r
long <- pda_calls_long(cluster_maj, c('Dillon', 'Marques', 'Michki', 'Nguyen'), coarse_map)
p_heat <- pda_call_heatmap(long)
umap_plots <- pda_consensus_umap(query_umap, cell_cons,
                                 c('Dillon', 'Marques', 'Michki', 'Nguyen'), coarse_map)
```

Export 300 dpi JPEGs at quality 100 and save the plot-ready coordinates and call
tables. State that the UMAP is the accepted display, not a new embedding.

Completion: two JPEGs, two plot-ready CSV files and a caption naming the
references, the label ontology and the agreement definition.

## 8. Validate and report

Test the annotation against evidence the mapping did not use:

- region and stage match between each reference and the query;
- a held-out reference or sample, with the same coarse ontology;
- label provenance and marker concordance for the stable calls;
- the agreement distribution, not only the modal label.

Report stable calls separately from reference-dependent and unresolved calls.
Do not adopt a fine label such as `NB_typeI` as shared unless its markers are
concordant across the references that support it.

Completion: a validation record naming the held-out unit, the agreement
distribution and every unresolved label; the report states the reference
dependence.

## Validation

Run `Rscript --vanilla tests/test_consensus.R` from the skill root. The fixture
uses synthetic data frames only, so it is a file utility and needs no persistent
interpreter. The real-data run, activation prompts and limits are in
[validation](references/validation.md); the metrics, mapping settings and observed
failure modes are in [methods](references/methods.md).

Completion: the test passes from a clean shell and the validation record is dated.

## Decision request

1. **Reference set and region match.** Which references, and is each region
   (central brain, optic lobe, VNC) appropriate for the query?
2. **Label ontology.** Which coarse categories, and which fine labels are
   comparable across references?
3. **Route.** Joint reference or per-dataset mapping, given the within-label
   mixing evidence?
4. **Consensus rule.** Tie handling, minimum agreement for a call, and whether an
   unresolved category is allowed.
5. **Validation design.** Which held-out reference or sample, and what agreement
   or marker evidence counts as support?

Each choice changes the labels downstream. Continue only independent work whose
result does not depend on the answer.

## Limits

- The consensus is a vote, not replication; correlated references inflate
  apparent agreement.
- Seurat transfer scores are similarity scores, not calibrated probabilities.
- Region mismatch (VNC or optic lobe against a brain tumour) can dominate the
  nearest call.
- The synthetic tests check the helper logic, not the biology.
- A joint embedding that looks mixed in a UMAP may still separate within labels;
  report the within-label fraction.
