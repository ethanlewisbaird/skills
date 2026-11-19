# Confounds and controls

Read this at the partition audit and the falsification battery. Each confound has
a symptom, a test and an expected direction; the battery is the six controls at
the end.

## Partition confounds

**Unstable boundary.** The pair separates at one resolution and merges at another.
Test: recluster at neighbouring resolutions and seeds, subsample 80%, report the
Jaccard of each cluster across runs. Reading: a pair that dissolves was one state.
Consequence: downgrade to correspondence.

**Mixed neighbourhood.** Cells of X and Y share nearest neighbours. Test: fraction
of each cluster's k neighbours in the other cluster. Reading: above roughly a
quarter, the boundary is a label rather than a state. Consequence: no ancestry
claim.

**No intermediates.** X and Y are distinct states with an empty gap. Test: count
cells with mixed neighbourhoods and inspect the bridge. Reading: an empty bridge
means an ordering of two states, not a progression between them. Consequence: L1
or L2 at most.

## Cell-level confounds

**Doublets.** A doublet of X and Y sits between them and creates a false bridge.
Test: doublet score or class on bridge cells against the two clusters, and the
doublet rate on the bridge. Reading: bridge enrichment means the arrow is a
capture artefact. Consequence: remove and refit; if the arrow disappears, report
the artefact.

**Ambient RNA.** Contamination from a abundant neighbour adds its transcripts to
a low-complexity cluster. Test: soup profile or per-capture contamination
estimate, and marker detection in low-count cells. Reading: a cluster whose
markers track its neighbours' abundance. Consequence: correct counts first.

**Depth and complexity.** A depth gradient orders clusters by detection, not by
biology. Test: down-sample counts to a common depth, recompute the flow. Reading:
the arrow survives matching or it was depth. Consequence: matched analysis is the
claim; the unmatched one is a quality result.

**Cell cycle.** Cycling cells form their own manifold and pull a progenitor
cluster out of the lineage. Test: phase composition per cluster and the flow
after removing cycling cells. Reading: an arrow that exists only through the
cycling fraction. Consequence: report proliferation separately.

**Stress and dissociation.** A stress programme creates a branch that looks like a
terminal fate. Test: known stress markers and the sample distribution of the
branch. Reading: shared across samples and dominated by stress genes. Consequence:
a quality state, not a lineage.

## Design confounds

**Sample or condition composition.** X is mostly one library and Y mostly another.
Test: per-sample counts for the pair, and the flow recomputed per sample. Reading:
an arrow that only exists pooled is a contrast between libraries. Consequence: fit
within sample; report the pooled version as descriptive.

**Perturbation axis.** A knockdown or treatment shifts a whole programme, so the
treated cells order along the perturbation rather than along development. Test:
the same edge estimated in control cells alone. Reading: sign change or collapse
means the arrow is the perturbation. Consequence: name the arrow after the
condition, not after development.

**Confounded time points.** Each time point is one library. Test: whether time and
batch are the same factor. Reading: they are, so time cannot be separated from
library. Consequence: no temporal claim; the time axis is a covariate.

## The six controls

| Control | Procedure | Pass | If it fails |
| --- | --- | --- | --- |
| Anchor flip | reverse the anchor and refit | the predicted sign flips | something else drives the result; find it |
| Method class | fit a second, assumption-distinct class | same sign on the edge | cap at descriptive |
| Per-sample sign | estimate `D` independently per sample | all samples agree | the arrow is composition |
| Size balance | downsample clusters to equal n and refit | sign unchanged | the arrow is cluster size |
| Confound | remove doublets, match depth, drop cycling | sign unchanged | report the confound as the finding |
| Gene permutation | permute gene labels or shuffle expression within cluster | observed `|D|` above the null | no expression structure supports the edge |

An anchor flip that does **not** change the sign is the most informative failure:
it proves the method ignores the anchor and the geometry or the cluster sizes are
producing the arrow.

## Size bias in a symmetric graph

A kNN adjacency is not symmetric: cell i can have j among its k neighbours without
the reverse. The per-cell fraction also scales with the source cluster size, and a
cluster-pair total scales with cells times k, so an unnormalised comparison can
report the opposite direction to the one that survives correction.

Correct in this order. Divide by cells times k. Then compare the two orientations.
Then match n and recompute inside the matched set. Then report local density,
because residual asymmetry after matching is a density or geometry effect at the
boundary, not ancestry.

A cluster with several similarly strong neighbours is a junction. Report the
competing edges and treat a linear chain through a junction as a hypothesis that
needs an anchor, not a finding.

## Not assessable

A check whose metadata is constant, missing or confounded is reported as not
assessable with the reason. Constant doublet calls, a single sample per time
point, and a barcode layer with no coverage are the common cases. Recording them
as passed is the failure mode.

## Replication

The sample is the unit. Cells within a sample are not independent, and a
cell-level p-value on 5,000 cells from one library measures library size, not
reproducibility. With two samples the per-sample check is a sign statement, not a
test; say so. With three or more, report the sign count and a paired statistic
across samples.

A direction that agrees in every sample but reverses under a second method class
is a geometry result. A direction that agrees across methods but in one sample is
a library result. Both are reported as such.
