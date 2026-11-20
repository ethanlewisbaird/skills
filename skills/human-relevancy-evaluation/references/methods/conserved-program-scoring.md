# Conserved program scoring

Claim: a human disease-associated signature remains measurable when projected into the model. The result is measurement feasibility, not evidence that the model has the disease.

## Contract

- A pinned human signature with original membership and source provenance.
- An accepted orthologue projection and a fixed expressed/assayed model background.
- A coverage audit with separate counts for original entries, resolved IDs, mapped orthologues, assayed features and expressed features.
- A scoring unit chosen before scores exist: each distinct model gene contributes once per program, even when several human partners project onto it.

Set minimum distinct model genes and a minimum retained original-signature fraction before scoring. A gate such as ten genes or twenty percent from one pilot is exploratory, not a universal validity threshold. Keep signatures that fail the gate as coverage limits, not as biological absence.

## Project and score

For each model gene, average the qualifying human partners' expression. The arithmetic mean is the common-axis projection; a median is a sensitivity that keeps every qualifying pair. Rank the projected values within each human specimen on the fixed background.

Use the uncentred up-only mean-rank score:

```text
score = (mean rank of program units - (m + 1) / 2) / (N - m)
```

Here `N` is the fixed background size and `m` the number of program units. The score lies on 0 to 1. A value of 0.5 is the middle of the fixed background; it is not the model-cohort mean, a normal baseline or a probability. No gene-wise centring across samples is applied.

Score the model samples on the same fixed background. Report every sample and series range; do not present a pooled mean as a replicate-based estimate.

## Human validation

Use the fixed patient split. In held-out patients, compare the projected or family score with the full native marker score. Also compare against the disjoint omitted markers and against other program sets. Report the correlation and the own-versus-other margin.

Expression-matched random sets test whether a score is unusual given the background. Match on training-only expression bins and copy-number category, exclude every program set, and keep the draws fixed by seed. These are descriptive controls, not population tests.

A coherence guide such as rho 0.7 is a review flag, not an adoption rule. A signature can validate while a family variant weakens it; report both.

## Quantification

Keep native counts, TPM and rank-based views distinct. Do not call rounded TPM counts, log them blindly or silently substitute one matrix for another. When the model library chemistry is unresolved, retain a count-based sensitivity. Unassayed family members are missing measurements, never zero.

## Family variant

An independently defined orthogroup can replace a gene-level unit when many-to-many correspondence makes a single marker ambiguous. The family module covers member policy, aggregation and coexpression. Keep the gene-level and family-level results named separately; one does not replace the other.

## Checks

- Reconstruct the coverage denominators and every distinct-unit count.
- Recompute program scores from saved projected values and confirm the formula and background size.
- Verify that each model gene contributes once and that omitted markers are disjoint.
- Confirm held-out patients are the fixed test set and no test patient enters selection.
- Check random-set membership, seed, bin matching and exclusion of program sets.
- Confirm ties are resolved at the documented precision and upstream inputs are unchanged.

## Reading

| Pattern | Supported reading |
| --- | --- |
| Projected score tracks the native human score in held-out patients | The signature is measurable in the model |
| Score tracks the full signature but not its omitted markers | Projection preserves shared variation; marker identity is unresolved |
| Score is lower in the model than in human disease | A measurement difference; not absence of the program |
| Score depends on family aggregation or quantification | The result is conditional on an unvalidated unit or measurement |

Name the signature, coverage, scoring unit, background and human validation in every claim. Do not convert a score into a disease probability or a cell fraction.
