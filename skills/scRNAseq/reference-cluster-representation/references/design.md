# Design, metrics and pitfalls

## What the assessment estimates

The reference defines a fixed set of labels. The query contributes cells. The
assessment asks whether each reference label has query cells that (a) transfer to
it with adequate confidence, (b) carry its markers, and (c) occur at a frequency
compatible with the matched reference subset. It also asks whether the query's own
clusters split or merge reference labels.

It does not estimate biological identity, population absence, or a genotype effect.
Those require independent markers, replicated biological units and, for abundance,
a composition design with more than one sample per group.

## Match the comparator

Use the reference subset that shares the query's genotype, condition, timepoint or
capture. Comparing a wRi query with a pooled flp+gal reference confounds the
reference label composition with the reference genotype composition. Keep a
contrast subset where one exists; it turns "the query resembles the reference" into
"the query resembles the matched subset more than the contrast".

If no matched subset exists, say so and treat the comparison as descriptive.

### Do not pool away the matched structure

Pooling reference subsets (ages, timepoints, captures, genotypes) creates an
intermediate composition. A query can sit closer to that intermediate than to any
real subset, which is an aggregation artefact rather than evidence of a match.
Report the finest matched subset first and pooling only as a sensitivity. If the
query's age is unknown, the age-specific comparisons are the informative ones.

## Can the label carry a loss claim?

A label must be defined in the matched reference subset before the query can be
said to lack it. Test the matched subset alone, not the full atlas:

- **recall**: the largest fraction of the label's matched cells that one refit
  cluster contains;
- **purity**: the fraction of that refit cluster that belongs to the label;
- **partner**: the next most common original label in the same refit cluster.

| recall | purity | Status | Reading |
|---|---|---|---|
| high | high | `distinct` | the label is a recoverable unit |
| high | low | `merged_with_<partner>` | the cells stay together but the boundary does not exist in this scope |
| low | high | `fragmented` | the label splits into several units |
| low | low | `unstable` | neither the cells nor the boundary are recoverable |
| any | any | `limited` | fewer matched cells than `min_reference_cells` |

High recall with low purity is a merge, not dispersal. A merged label cannot be
`not_detected`; its query evidence describes the merged family. Use **CHOIR**
`compareClusters()`, a seed/resolution stability run, or a matched-scope refit.
CHOIR tests whether the two clusters are distinguishable by a permutation-tested
classifier; the refit measures whether they are separated in practice. A refit
merge with a classifier split means the partition, not the signal, is missing:
report the merge for the query comparison and test a finer partition before
combining the labels. Report accuracy and its variance percentile, not only the
merge/split call. Neither test establishes a biological boundary.

## Expected query count

For label \(k\) and query sample \(s\):

\[
E_{ks} = n_s \times \frac{n_k^{matched}}{n^{matched}}, \qquad
\text{obs/exp} = \frac{n_{ks}}{E_{ks}}.
\]

Report `E` beside the observed count. A label expected at fewer than
`min_cells` cells cannot support an absence claim; the query's cell budget, not
the biology, is the limiting factor. The expectation assumes equal composition,
capture and depth, so it is a sampling baseline, not an abundance test.

## Query attrition

A query label can be lost before mapping. Report the upstream-to-working cell
retention and, for each label, the marker-signature score in excluded versus
retained query cells. `excluded - retained >= min_delta` (default 0.1 on mean
log-normalised expression) is `enriched`; otherwise `not_enriched`. An enriched
excluded fraction blocks `not_detected` and gives `unresolved_attrition`. This
is a gate, not a test: the excluded cells are a selected fraction, and their
scores are not independent of the filters that removed them.

## Metrics

For reference label \(k\) and query sample \(s\):

- query fraction \(q_{ks} = n_{ks} / n_s\);
- matched reference fraction \(r_k = n_k / n_{matched}\);
- percentage-point difference \(100(q_{ks} - r_k)\);
- log2 enrichment \(\log_2((q_{ks} + \epsilon)/(r_k + \epsilon))\), \(\epsilon = 0.5\);
- composition distance: Jensen-Shannon distance
  \(JSD(p,q) = \frac12 \sum_k p_k \log_2(p_k/m_k) + \frac12 \sum_k q_k \log_2(q_k/m_k)\),
  \(m = (p+q)/2\);
- rank concordance: Spearman correlation of the label fractions;
- marker delta: detection in assigned query cells minus detection in the remaining
  query cells, for validated reference markers;
- query-cluster purity: largest reference-label fraction within a query cluster;
- entropy: \(-\sum_k p_k \log_2 p_k\), normalised by \(\log_2 K\).

Jensen-Shannon is bounded in [0, 1] with log2. It is a descriptive distance, not a
test statistic.

## Verdict rules

Declare the rules before mapping. Recommended defaults:

| Rule | Default | Meaning |
|---|---|---|
| `min_cells` | 10 | fewer query cells cannot support a representation claim |
| `min_reference_cells` | 20 | rarer reference labels get `limited_reference` |
| `min_median_score` | 0.5 | transfer confidence floor |
| `min_marker_fraction` | 0.5 | at least half the markers must be enriched |
| `min_marker_delta` | 0.1 | 10 percentage points of detection difference |
| `shift_pp` | 5 | composition difference treated as material |
| `min_purity` | 0.7 | matched-scope boundary floor |
| `min_recall` | 0.7 | matched-scope cell-recovery floor |
| `min_attrition_delta` | 0.1 | excluded-fraction score excess that blocks absence |
| `ref_min` / `query_max` | 0.5 / 0.1 | marker discordance rule |

Apply the verdicts in this order; the first matching row wins:

| Verdict | Rule |
|---|---|
| `limited_reference` | matched reference n < `min_reference_cells` |
| `unresolved_validation` | the label failed held-out validation |
| `indistinct_in_scope` | matched-scope status is `merged_with_<partner>` |
| `unresolved_reference_definition` | the label's own cross-sample marker panel is weak |
| `unresolved_attrition` | query cells are absent or scarce, and the excluded fraction is `enriched` |
| `not_detected` | no query cells assigned; scope is `distinct`; attrition is not `enriched`; validation passed |
| `unresolved_low_confidence` | few query cells, score below floor, or marker fraction below gate |
| `state_altered` | score and cell number pass, but a marker detected in >= `ref_min` of matched reference cells is detected in <= `query_max` of the query's assigned cells |
| `composition_shifted` | representation supported, but the percentage-point difference >= `shift_pp` |
| `supported` | all gates pass |

Report a sensitivity table for the score floor, marker fraction, shift and
matched-scope purity. The verdict is a reporting device, not a biological
boundary.

`not_detected` means no query cell transferred to a label that is defined in the
matched scope, with adequate confidence, after query attrition was checked. It
is not proof of absence: the state may be rarer than the query's cell budget,
absent from the sampled stage, or missed by the mapping. State which remains
possible. A `not_detected` row with `scope_status` or `attrition_status` of
`NA` is provisional; carry `not_assessed` and do not describe it as confirmed.

A label without a validated marker panel can pass the score and composition gates.
Carry `marker_gate = not_assessed` into the table and describe that verdict as
weaker than a marker-gated one. A single held-out fold with low precision is a
warning about transfer stability, not a property of the query.

## Label transfer is not identity

- Scores are anchor-weighted similarities, not calibrated probabilities.
- A high score can reflect shared markers, ambient RNA or a broad state.
- A label can win because the reference is imbalanced.
- Held-out reference samples validate the transfer procedure, not the query's
  biology. If the reference has one sample per genotype, held-out folds cannot
  separate genotype from sample.

## Composition is not abundance

Cell-level label fractions are affected by dissociation, capture, cell-size,
ambient RNA, QC and the reference label granularity. Without replicated
biological units, report descriptive differences and avoid p-values. Permuting
cells treats cells as replicates and is pseudoreplication.

## Marker circularity

Markers used to define or validate the reference labels may overlap the features
used to fit the mapping. Prefer markers that were selected in a different dataset
or fold, report overlap with mapping features, and use original query counts.
Marker detection is supporting evidence, not independent proof.

## Query clusters

Reference representation is cell-level. Query clusters add a second view: a
reference label can be split across query clusters, or several reference labels
can merge into one query cluster. Report both directions. Do not choose a query
partition inside this assessment unless the analysis question requires one.

### Merges

A query cluster that spans two reference labels is a merge, not an error. The
per-cell composition table still estimates both labels; the crosstab records that
the query partition did not separate them. If the merge is caused by resolution,
compare a finer partition. If the two reference labels are arbitrary splits of a
continuum, the merge is the more honest description. The skill does not force a
one-to-one mapping.

### Query-cluster status

`rr_query_cluster_status()` separates four outcomes:

- `reference_dominated`: one reference label accounts for at least 0.7 of the
  cluster, with adequate score and marker support.
- `mixed_reference`: at least two labels each account for at least 0.2.
- `unresolved`: low score, weak marker support, or neither a dominant nor a mixed
  pair.
- `not_explained_by_reference`: purity below 0.5 with a low score. This is a flag
  for a state the reference does not explain, not evidence that the cluster is
  novel.

`rr_reference_label_split()` reports whether a reference label is concentrated in
one query cluster (at least 0.7 of its cells), split (two clusters each at least
0.2), or diffuse.

### Novelty

Label transfer cannot prove novelty. A genuinely new state that resembles one
reference label can transfer with a high score and pass a marker gate. A
`not_explained_by_reference` result says only that the reference is a poor
explanation. A novelty claim needs marker coherence, separation from reference
cells in a joint representation, and ideally a reference-free or cross-dataset
comparison. Keep that analysis separate from this skill.

## Marker discordance

Aggregate marker fractions hide a single decisive mismatch. For each label,
compare per-gene detection in the query's assigned cells with detection in the
matched reference cells. Flag a gene as discordant when reference detection is
at least `ref_min` and query detection is at most `query_max`. One such gene is
`state_altered` when the cell number and score pass: the program is present but
not in the reference configuration. The marker panel must not have been used to
fit the mapping; if it was, the check is supporting evidence only.

## Common failure modes

| Symptom | Likely cause | Check |
|---|---|---|
| A named old cluster is absent | rarity, merge in matched scope, query attrition, or true absence | expected count, scope adequacy, attrition audit |
| A label is spread across many query clusters | weak reference definition or diffuse scores | per-gene marker check, split status, matched-scope purity |
| Only a few cells remain after filtering | attrition, not biology | retention accounting, excluded-fraction scores |
| Every query cell maps to a few labels | reference imbalance or weak anchors | score distribution, held-out confusion |
| A label has high scores but no markers | shared program, ambient or doublets | marker delta, ambient estimate |
| Query composition differs sharply from the matched subset | condition effect, age/capture difference, or true composition change | per-sample composition, depth, QC |
| Query has fewer cells than the reference label needs | sampling, not absence | cell budget, rarefaction |
| Clusters look pure but labels are unstable | resolution, not identity | label entropy, score margin |
| Matched and contrast subsets are equally distant | mapping failure or no genotype signal | JSD, rank correlation, projection |
