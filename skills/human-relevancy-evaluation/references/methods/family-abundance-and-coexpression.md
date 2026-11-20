# Family abundance and coexpression

Claim: family-level abundance agrees or differs between species, and member copies co-vary within their own species. This is not gene-level functional equivalence.

## Define the groups

Use independently defined orthogroups, such as a pinned OrthoDB release, rather than merging groups through cross-group candidate links. Record the release, orthology level, organism identifiers and membership checksum. Retain every candidate mapping pair in an audit even when a pair conflicts with the group definition.

Fix the eligible group background before scoring. A group normally needs at least one same-group supported pair in the expressed/measured mapping. Keep these views separate:

- **All members**: every uniquely resolved, assayed member, including low or zero expression.
- **Supported members**: only members participating in same-group supported pairs.
- **Complete groups**: groups whose members resolve uniquely and are assayed in both species.

Unassayed members are never imputed as zero. No source gene contributes to more than one group.

## Aggregate

Sum linear abundance across measured members within each species independently. Rank the summed values on the same fixed group background within each sample. Each group contributes once. Tie summed abundances at a documented precision, such as twelve significant digits, before ranking so floating-point summation does not break mathematical ties.

Keep both model quantifications when library chemistry is unresolved. Report the family rank percentile for every model sample and human project; do not pair a model sample with a human patient.

## Member coexpression

Within each species, compute Spearman correlation across specimens between a member's abundance and the sum of the other measured members. Exclude the tested member from its peer sum. A single measured member or a constant member or peer vector gives `NA` with a reason, never a perfect correlation.

Report the dominant member's share of family RNA, the number of measured members and the stability of the correlation. For the model, use leave-one-series-out subsets; for human data, use the fixed train/test split. These are exploratory stability checks, not confidence intervals.

Abundance agreement, within-species coexpression and cross-species functional equivalence are three different results. Similar family totals can coexist with different copy deployment.

## Targeted omission

When one ambiguous family carries a large share of a signature or background, run a post-hoc omission diagnostic. Remove the implicated units, rerank the remaining features within each sample, refit references and recompute the affected scores. Report the maximum change in the global comparison, the rank changes and the signature-specific change.

The diagnostic measures influence; it does not delete candidates or adopt a shorter signature. Keep the accepted mapping and results unchanged.

## Checks

- Reconstruct every group's member list, sum and rank from saved tables.
- Verify all-member and supported-member denominators and complete-group eligibility.
- Recompute member shares and peer correlations, including the target-excluded sum.
- Confirm singleton and constant cases are `NA` with reasons.
- Reproduce leave-one-series-out and train/test stability.
- Confirm the omission diagnostic reranks and refits references rather than only subtracting a term.
- Verify upstream family, mapping and expression outputs are unchanged.

## Reading

| Pattern | Supported reading |
| --- | --- |
| Family ranks agree across series and quantifications | Family-level abundance pattern is similar |
| Family ranks agree but members do not co-vary | Similar totals with different copy deployment |
| One member supplies most of the family RNA and peers do not track it | The family total is carried by one copy; functional equivalence is unresolved |
| Omitting a family changes a signature but not the global ranking | The family is locally influential and globally limited |

Name the group definition, member policy, aggregation and coexpression direction in every claim. Do not present a family rank as a gene correlation or select a functional orthologue because it improves the target-disease match.
