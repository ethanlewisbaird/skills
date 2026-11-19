# Verdicts and wording

Read this before writing any sentence that relates two clusters. The level fixes
the verb; the evidence fixes the level.

## Levels

| Level | Required evidence | Permitted | Forbidden |
| --- | --- | --- | --- |
| L0 | none, or the pair fails the partition audit | "these clusters cannot be ordered in this dataset" | any ordering or ancestry verb |
| L1 | similarity and marker continuity | "X resembles an immature Y", "X carries a programme consistent with Y" | "from", "descends", "derived", arrows |
| L2 | rooted order plus a stated anchor and a passing audit | "under the anchor A, X orders downstream of Y" | dropping the anchor from the sentence |
| L3 | L2 plus per-sample and method-class agreement | "X is downstream of Y across samples and methods" | "descends from" |
| L4 | shared heritable marker with coverage stated | "X and Y share a clone" | extending a clone to unmarked clusters |

"Descends from", "arises from", "gives rise to" and "lineage" belong to L4. A
figure may draw an arrow at L2 or L3 only if its caption states the anchor and
the level.

## Sentence templates

L0:

> Clusters X and Y cannot be separated at the current partition (silhouette,
> kNN mixing), so no ordering is supported.

L1:

> Cluster X carries an immature programme that resembles Y; the data do not
> establish an order between them.

L2:

> Under the anchor that A precedes B, cells order from Y through the bridge to X.
> The ordering is conditional on A and is not independent evidence for it.

L3:

> The Y-to-X direction holds in every sample and under two method classes, with
> the anchor genes held out of the fit.

L4:

> X and Y share barcodes at the stated coverage, consistent with a common clone.

## What to write when the answer is negative

A refusal is a result. Record:

- the pair and the partition;
- which audit check or control failed, with its statistic;
- what the data can still support (usually L1);
- the alternative explanation the failure points to — doublets, depth, condition,
  or cluster size.

> The Y-to-X direction reverses when the fit is restricted to control cells, so
> the edge follows the perturbation rather than development. We report a
> condition-associated ordering at L1 and no lineage claim.

## Figure caption contract

A directed cluster figure carries: the partition and resolution, the anchor, the
level, the number of samples the direction was checked in, and which edges failed
a control. An edge that failed a control is drawn dashed and named in the caption.

## Report paragraph contract

One paragraph per claim, in this order: the pair and direction; the evidence tier;
the anchor and its source; the battery result; the level and the permitted
sentence; the limitation. A reader should be able to reconstruct the level from
the paragraph without opening a table.
