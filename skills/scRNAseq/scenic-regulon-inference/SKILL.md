---
name: scenic-regulon-inference
description: Run pySCENIC on an accepted single-cell object and evaluate the result. Export log-normalized expression, infer transcription-factor regulons with seeded GRNBoost2 runs, prune with cisTarget motif databases, build a target-set-aware consensus, score activity with AUCell and specificity per cluster, and calibrate against permuted-expression and shuffled-adjacency controls. Use when inferring transcription-factor regulons, comparing regulon activity across states or conditions, or auditing a SCENIC run; differential expression, integration and annotation are separate workflows.
---

# SCENIC regulon inference

pySCENIC infers transcription-factor (TF) regulons — a TF plus the genes it is
inferred to regulate — and scores their activity in every cell. The product is a
consensus regulon set, an activity matrix, per-cluster and per-condition
summaries, and the controls that bound their interpretation. Ethan chooses the
cell scope, gene set, TF list, positive/negative regulons, number of runs, the
consensus threshold and what the downstream comparison may claim. The core risk
is specificity: co-expression plus motif enrichment recovers many modules even
from permuted expression, so a single run is not a result and the consensus and
negative controls carry the interpretation.

## Entry conditions

1. Use an accepted object whose expression layer is log-normalized (CP10K or
   equivalent). Raw counts make co-expression track library size; never export
   `counts`.
2. Load the object in a verified **persistent-analysis** worker. The export
   loads a research object; the network steps are separate Slurm jobs.
3. Confirm the TF list and motif resources, and record their versions. Verify
   that gene symbols in the object, TF list and motif rankings use the same
   namespace.
4. Record the decision request answers before inference: cell scope, gene set,
   TF list, positive/negative regulons and number of seeds.

Completion: a table naming the object, cells, genes, normalization, TF list,
database version and the overlap of genes and TFs with the database.

## Build and validate the loom

Export the log-normalized layer as genes × cells, drop genes detected in zero
cells and assert unique, non-empty gene and cell names. Write cell attributes
needed downstream (sample, batch, condition, cluster, source role). Build the
loom with the expression matrix as the default layer.

Check dimensions and order against the export tables, no duplicate or empty
genes/cells, no non-finite or negative values, a maximum consistent with
log-normalized data (not raw counts), and the fraction of genes and TFs present
in the motif database. Write the missing-gene and missing-TF lists; they bound
what the network can recover.

Completion: a validated loom plus a report with the matrix checks and the
gene/TF coverage numbers. `scripts/validate_loom.py` performs these checks.

## Infer the network

Run GRNBoost2 with `--sparse`, an explicit seed and the TF list. Use at least
five independent seeds; one run has no stability estimate. GRNBoost2 scales
roughly with cells, so a 2,000-cell pilot under-estimates a 50,000-cell run by
more than the cell ratio; time the pilot and request a generous walltime.

Record the seed, worker count, wall time and maximum memory for every run. A TF
that cannot enter the model because it is absent or constant is a coverage
result, not a failure.

Completion: one adjacency table per seed and a run log with the seed, command,
wall time and peak memory.

## Prune with cisTarget

Prune each adjacency with the organism's motif rankings and annotations, using
`--mask_dropouts` and the chosen positive/negative setting. State the NES, AUC
and rank thresholds and the minimum module size; defaults are NES ≥ 3, AUC 0.05,
rank 5,000 and minimum module size 20. `--all_modules` means both activating and
repressing regulons, not "modules without a TF".

Completion: one ctx table per seed, with the motif database and annotation
version recorded.

## Build the consensus

Parse each run into units of (TF, sign, target set). Merge repeated motif rows
for the same TF and sign. Keep a unit present in at least three of five runs; a
target is kept when it appears in at least half of the runs containing that unit
and the consensus set has at least 10 targets. Report the per-regulon run count,
target count, median pairwise target-set Jaccard and the TF-expression
correlation. A stringent set (five of five runs, at least 20 targets) is
reported separately; presence in all runs does not guarantee a stable target set,
so report low-Jaccard regulons explicitly.

Never average activity by TF name alone: different runs recover different target
sets, and a TF-name mean conflates them.

Completion: a consensus GMT, an annotated table with the support and Jaccard
columns, and a high-confidence subset. `scripts/consensus_regulons.py` builds
these. Keep per-run adjacency/ctx files only while building the consensus and
controls; once the consensus and calibration tables are recorded, archive or
remove superseded run directories through **storage-reconciliation**. Do not save
a full copy of the accepted object per run.

## Score activity and specificity

Score the consensus GMT with AUCell on the full loom, using an explicit seed and
the chosen AUC threshold (default 5% of genes). Keep the activity matrix separate
from any Seurat counts slot.

Summarise activity per cluster (mean AUC and its z-score across clusters) and
compute the rank-based regulon specificity score: rank regulons within each cell,
compare the within-cluster rank distribution with a uniform distribution by
Jensen–Shannon divergence, and report RSS = 1 − sqrt(JS). Report top regulons per
cluster with their run support and target count.

Completion: an AUC matrix and cluster mean, RSS and top-regulon tables.

## Calibrate with controls

Run the same pipeline on permuted expression: shuffle each gene's values across
cells, which preserves marginals and destroys co-expression. Run the same number
of seeds and the same consensus rule as the real data.
`scripts/make_pilot.py` builds the stratified pilot and its permuted counterpart. Also shuffle TF–target
pairs within each TF and re-run cisTarget on the real expression; this isolates
the enrichment step without another GRN.

Compare the real and permuted consensus at every candidate threshold. The
permuted count is the false-positive floor; a threshold that admits many null
regulons is not a high-confidence set. Report both the per-run and consensus
comparisons.

Completion: a calibration table of real versus null regulon counts at each
threshold, with the permutation and shuffle seeds recorded.

## Summarise states and conditions

Report mean activity and RSS per accepted cluster, with a heatmap of the top
regulons and feature plots for selected regulons. Use **single-cell-plot-style**
for palettes and limits.

For conditions, compute within-cluster mean activity per sample and per
condition. Treat cell-level condition tests as pseudoreplication unless
independent samples support the contrast; a single sample per condition makes
condition and batch the same factor. Use a genotype measured in two batches as a
batch-only comparison, and report effect sizes rather than p-values. Check
activity against the regulon's own TF expression, library size and source
(atlas/reference versus query) before calling a shift biological.

Completion: per-cluster, per-sample and per-condition tables and figures, with
the batch, source and TF-expression checks recorded.

## Interpret and record

Regulons are co-expression modules filtered by motif enrichment, not causal
networks. Motif matches do not prove binding, AUC is relative, and overlap with
a published programme can reflect a shared broad expression axis. State the
false-positive floor, the low-Jaccard regulons and the condition confounding in
the limitations.

Write the report with **scientific-report-writing** and keep the run record with
the command, commit, seeds, hashes, environment and Slurm job IDs. Update the
project decision record with the chosen settings.

Completion: a report, a run record and a decision entry, each pointing to the
same consensus table.

## Decision request

Present together, with options, assumptions and downstream effects:

1. Cell scope (full object, query-only, or a subset) and whether the atlas
   contributes to inference or only to scoring.
2. Expression layer and gene set (all genes or a variable-gene subset).
3. TF list and motif database version.
4. Positive-only or positive-and-negative regulons.
5. Number of seeds and the consensus threshold, including the high-confidence
   rule.
6. Validation design: permutation unit, number of permuted runs, shuffled-
   adjacency control and the acceptable null count.
7. What the condition comparison may claim: descriptive effect sizes or a
   replicated contrast.

## Validation

Run `python3 tests/test_consensus.py` and the structural checker from
**bioinformatics-skill-authoring**. The test covers signs, duplicate targets,
run support and the minimum-target rule on synthetic ctx tables. The real-data
evidence, job IDs and limits are in [validation](references/validation.md);
observed failure modes are in [gotchas](references/gotchas.md); parameter and
formula detail is in [method](references/method.md).
