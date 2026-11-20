# Bulk rank similarity

Claim: relative resemblance under a fixed, unselected conserved background. The result is an ordering of human projects, not a diagnosis or a lineage assignment.

## Contract

- A model-species matrix with a fixed expressed/assayed feature background, and a human matrix with patient and project labels.
- An accepted orthologue projection, normally every qualifying partner rather than a rank-filtered subset. The mapping policy comes from **orthologue-coverage**.
- A fixed patient split. No test patient enters a project reference.
- Metadata that identifies project, patient and specimen. Model samples are never paired with human patients.

Do not select features using disease markers, the desired project ranking or the model's agreement. Do not centre genes across model samples or human cohorts unless the claim is explicitly relative change; correlation centres vectors across features, which is a different operation.

## Build the human reference

Within each training patient, rank the fixed features by within-sample abundance. For each project, take the median rank per feature across its training patients and rerank the resulting vector. This gives one reference profile per project with equal patient weight; state whether projects then carry equal weight in the summary.

Join the split by exact sample IDs and record the number of patients per project. A human-only benchmark assigns each held-out patient to a project using the same representation. Report its accuracy and per-project recall. The benchmark shows that the representation separates human labels; it does not calibrate cross-species ranks.

## Build the model profile

Rank the fixed features within each model sample. Keep every sample visible and report series ranges rather than a pooled mean alone. When library chemistry is unresolved, keep an exon-length-adjusted view and a count-only view; name the primary one and treat the other as sensitivity. Exon-union length is an approximation to effective transcript length.

## Compare

Use Spearman correlation across the fixed features between each model sample and each project reference. Report the target project's rank among all projects, the highest-ranked project, and the target-versus-comparator difference in correlation units. A single unrelated comparator is illustrative; the full project panel is the specificity context.

Small absolute correlation differences can still be consistent across samples. Report the difference and the per-sample range. Do not assign population p-values when the model samples are not independent biological replicates.

## Sensitivities

Change one thing per analysis and keep the pools or features otherwise frozen:

- mapping representation, such as a gene projection versus independently defined family groups;
- model quantification, such as length-adjusted versus count-only;
- feature background, including the expressed/assayed eligibility rule;
- leave-one-sample-out and leave-one-series-out;
- gene-label permutation and orthogroup-block permutation;
- targeted omission of an ambiguous family that carries a large share of the signature or background.

Label each as a sensitivity, not a replicate. A rank that survives every setting is more robust than one that does not; neither becomes a disease probability.

## Checks

- Feature count and order match the mapping and both matrices; no missing values after the join.
- Every reference uses only training patients; the test IDs are disjoint.
- Recompute all correlations, project ranks, target ranks and the benchmark accuracy from saved tables.
- Verify the number of model samples and series, and that both quantifications use the same feature background.
- Confirm accepted upstream tables and inputs are unchanged.
- Keep a compact rank-profile export for independent checks.

## Reading

| Pattern | Supported reading |
| --- | --- |
| Target ranks above unrelated projects in every sample and setting | Relative resemblance under this metric |
| Target ranks below an unrelated project consistently | The metric does not prioritize the target; do not call it evidence of no relevance |
| Ranking changes with mapping or quantification | The result depends on an unvalidated measurement choice |
| Human benchmark is strong but cross-species differences are small | The representation separates human labels, not species or disease identity |

State the comparison set, metric and feature background in every sentence. Bulk composition, proliferation, developmental stage, technology and mapping loss remain plausible explanations, not established mechanisms.
