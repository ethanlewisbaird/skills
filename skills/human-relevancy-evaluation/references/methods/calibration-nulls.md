# Calibration nulls

Purpose: separate the claimed correspondence from feature sampling, label organisation and a few large groups. A null is only as good as its exchangeability unit.

## Choose the null

| Null | Preserves | Destroys or tests | Use |
| --- | --- | --- | --- |
| Gene-label permutation | Expression distribution and feature count | Gene correspondence | Bulk rank similarity; asks whether the observed ordering needs matching genes |
| Orthogroup-block permutation | Family co-variation and group sizes | Group-to-group correspondence | Family-aware bulk, specificity and annotation ranks |
| Bootstrap resampling | Observed correspondence | Feature sampling only | A feature-sampling interval, not a p-value |
| Role or state label permutation | Cell counts and graph structure | Role or state assignment | Single-cell role weights and state structure |
| Leave-one-library-out | The remaining libraries | One library's contribution | Winner stability across model libraries |
| Split-half by source study | Role size and broad composition | Within-role source balance | Reliability of a role weight |

An expression-matched permutation can be spuriously narrow when the two profiles are already correlated; permuting within expression bins leaves much of the pairing intact. Use it only with a demonstration that it removes the correspondence, or omit it.

## Run and report

Fix the seed and draw count. Report the observed effect, the null mean, the null standard deviation or a percentile interval, and the empirical p-value. For a bootstrap, report the interval and do not attach a p-value. For a label permutation, report the null distribution of the winner or of the state contrast, not only a global p-value.

State the exchangeability unit: genes, orthogroup blocks, cells, libraries or source studies. A p-value from gene permutation is not biological replication, and a p-value from cell permutation is not sample-level inference.

## What nulls cannot fix

- Role or disease confounded with source study. Permuting labels reorganises the graph but does not separate disease from study.
- Tissue composition, developmental stage, proliferation and library chemistry.
- Reference selection made after seeing the result.
- A model with one library per condition; no permutation creates independent replicates.
- Mapping coverage that removes the genes carrying the signal.

Name these as limitations of the design, not as properties that more permutations can repair.

## Decision gate

Null definitions, permutation units and the acceptance rule are Ethan's methodological decisions. Propose the table, the exchangeability unit and the number of draws, then wait. Treat an unaccepted null as provisional even when it has already run.

## Checks

- Recompute the accepted scores or weights before applying any null; the maximum absolute difference should be at the reported numerical precision.
- Verify label sizes and role or group counts are preserved by each permutation.
- Confirm no test patient, donor or library enters a reference or training half.
- Reproduce the seed, draw count and null summary from the saved table.
- Confirm the null destroys the intended correspondence on a small fixture, not only on the real data.

## Reading

| Pattern | Supported reading |
| --- | --- |
| Observed effect far outside a gene-label null | The ordering needs the matched genes, not just the feature distribution |
| Observed effect inside an orthogroup-block null | The result is compatible with family-level structure |
| Winner changes under leave-one-library-out | The winner is library-dependent |
| Split-half differences exceed the role gap | The role difference is within reliability error |
| Null p-value small but the absolute effect is small | A detectable but small difference; report both |

Keep the null result beside the effect size. Do not report a p-value without the comparison set, the exchangeability unit and the null definition.
