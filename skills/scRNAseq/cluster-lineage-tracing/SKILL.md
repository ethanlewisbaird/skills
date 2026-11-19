---
name: cluster-lineage-tracing
description: Test whether one cluster is ancestral to another. Classify the question as clonal, temporal, transcriptional, compositional or correspondence, audit whether the clusters can carry an ancestry claim, then fit only the direction-bearing evidence the data supports and run the falsification battery. Use when asking where cluster X came from, whether X descends from Y or from Z, which progenitor a differentiated cluster arises from, or whether a trajectory direction is real; annotation, integration, abundance and condition contrasts are separate workflows.
license: MIT
---

# Cluster lineage tracing

An ancestry claim is a claim about history, and expression similarity is not
history. This skill produces the direction matrix, the control table and the
claim level for one cluster-to-cluster question. The model class, the anchor and
the accepted verdict are Ethan's decisions. The failure it prevents is a
partition artefact or a perturbation axis reported as a lineage.

## Entry conditions

1. Name the pair and the direction: `X <- Y`, or `X <- Y` against `X <- Z`.
2. Fix the partition: object path, label column, resolution. Cluster labels are
   specific to one model and do not transfer between objects.
3. Confirm clustering, integration and annotation are settled upstream.
4. Record whether X and Y share samples. A pair separated by sample or condition
   cannot carry ancestry.

Completion: a question card naming the pair, the direction, the partition and the
comparisons that stay out of scope.

## Classify the question

Five questions share the phrase "came from".

| Question | Asks | Direct evidence | Owner |
| --- | --- | --- | --- |
| Clonal | same clone? | barcode, mtDNA, CNV | this skill |
| Temporal | present earlier? | replicated time points, metabolic label | this skill |
| Transcriptional | immature version? | ordered axis plus anchor | this skill |
| Correspondence | same state? | label transfer, joint partition | **reference-cluster-representation** |
| Composition | A's cells become B's? | replicated condition contrast | **single-cell-differential-expression** |

Route a correspondence or composition question before fitting anything. Reporting
one in ancestry language is the error this skill exists to prevent.

Completion: one row chosen, with the reason the other four do not apply.

## Audit the partition

An ancestry claim inherits every weakness of the partition it is built on. Run
these on the named pair before any model:

| Check | Reading |
| --- | --- |
| Stability under resampling at one resolution | a pair that dissolves was one state |
| kNN mixing between the pair | high mixing leaves no boundary to cross |
| Size-matched adjacency | raw adjacency favours the larger cluster |
| Doublet enrichment on the bridge | bridge cells that are doublets explain the arrow |
| Depth, complexity and mitochondrial match | a depth gradient orders clusters by quality |
| Sample and condition composition | an arrow between conditions is a contrast |
| Presence of intermediate cells | none means an ordering, not a progression |

Cross-resolution Jaccard measures split and merge, not stability. A cluster with
several similarly strong neighbours is a junction, and a linear chain through it
is a hypothesis. A check whose metadata is constant is reported as not
assessable, not as passed.

A pair that fails stability or mixing cannot carry ancestry; downgrade it to
correspondence. A pair with no intermediate cells supports an ordering only.

Completion: one row per pair with pass or fail per check, and the downgrade
decision stated.

## Inventory the direction-bearing evidence

State what the dataset can establish before fitting. Record:

- heritable barcodes, mtDNA or CNV calls and their coverage;
- time points, with the number of independent samples per time point;
- unspliced counts: genes fitted, velocity genes, non-NaN fraction and the
  spliced-to-unspliced ratio;
- any root, terminal state or developmental anchor available from prior work.

The velocity numbers decide whether kinetics can carry an arrow. Report them and
let Ethan set the gate; a small velocity-gene count is a refusal, not a tuning
problem. Assumptions, thresholds and the evidence ladder:
[evidence_and_anchors](references/evidence_and_anchors.md).

Completion: an inventory naming the highest claim level the data can reach, with
the numbers that justify it.

## Fit one model at a time

Fit into a copy and leave the accepted object byte-identical. Name reductions and
graphs after the model. Fit kinetics on unintegrated counts; an integrated
embedding has already moved cells toward each other.

Record method or kernel, anchor, feature set, dimensions, neighbours and seed.
Check how much the anchor moves the feature set before treating a gene hold-out as
a control: a handful of genes among thousands does not shift an unsupervised
embedding, and cluster labels already encode their own markers. Hold the anchor
out when the model is supervised or the anchor set is large enough to matter, and
report the influence either way.

Completion: one fitted model with its parameters recorded, and the source object
unchanged.

## Collapse cells to cluster flow

Use the library's own transition matrix. Hand-aggregating a stored velocity graph
mixes up the direction convention and returns a reversed answer that looks
plausible.

Report a directed matrix with both orientations and with the normalisation
stated. Per-source and per-cell normalisations answer different questions:
per-source asks whether cells leave, per-cell asks how far the average cell goes.
A cluster-pair total scales with the source cluster size, so divide by cells times
k before comparing pairs. A directed kNN graph is not symmetric even when the
point cloud is, and its per-cell fractions also depend on local density; report
both before reading an asymmetry.

```r
source("scripts/lineage_audit.R")
flow <- lt_cluster_flow(transition, labels)
direction <- lt_flow_direction(flow, pairs)
```

Completion: a cluster-by-cluster-by-direction table traceable to cell counts.

## Run the falsification battery

Every direction claim carries all six rows.

| Control | Catches | Pass |
| --- | --- | --- |
| Anchor flip | a direction that survives its own anchor reversing | the sign flips |
| Method class | a result that is one algorithm's geometry | a second class agrees |
| Per-sample sign | one library or condition driving the arrow | sign agrees across samples |
| Size balance | cluster size shaping the flow | sign survives downsampling |
| Confound | doublets, depth or ambient producing the bridge | sign survives removal and matching |
| Gene permutation | an arrow appearing without expression structure | statistic outside the null |

An anchor flip that leaves the sign unchanged means something other than the
anchor is driving the result. A method-class disagreement caps the claim at
descriptive. The sample is the replication unit; cells are not replicates.
Definitions and the expected direction of each test:
[confounds_and_controls](references/confounds_and_controls.md).

Completion: six rows per claim, each with its statistic and its outcome.

## Assign a claim level

Pick the level the battery supports, then use only that level's sentence. Worked
wording: [verdicts_and_wording](references/verdicts_and_wording.md).

| Level | Evidence | Permitted sentence |
| --- | --- | --- |
| L0 | pair fails the audit, or no direction-bearing evidence | this dataset cannot order the pair |
| L1 | similarity only | X resembles an immature Y |
| L2 | rooted order under a stated anchor | under the anchor, X orders downstream of Y |
| L3 | direction replicated across samples and method classes | X is downstream of Y across samples |
| L4 | shared heritable marker | X and Y share a clone |

"Descends from" belongs to L4. L2 and L3 are ordering claims and keep the anchor
inside the sentence.

Completion: every claim mapped to one level and one permitted sentence.

## Record and plot

Save the direction matrix, the control table, the per-sample flows and the
cluster-level graph: nodes are clusters, edge width is support, a dashed edge
marks a failed control. Save embeddings and assignments before discarding a
provisional model so a recolour does not require a refit.

The run record names the persistent session and the Slurm job.

Completion: tables, figures and a run record naming the session and the job.

## Decision request

Present together, with options and consequences: model class and its assumptions;
the anchor and its source; the held-out feature set; the replication rule; the
policy for pooling conditions; and the claim level each result may use. Pause the
steps that depend on each answer and continue the audit meanwhile.

## Validation

```bash
Rscript --vanilla tests/test_lineage_audit.R
```

The fixture covers a separated pair, an overlapping pair, a directed chain, a
reversed chain, a symmetric graph, a single reversed sample, missing labels and
shuffled cell order. Synthetic behaviour is not a biological conclusion; the
real-data record is in [validation](references/validation.md).
