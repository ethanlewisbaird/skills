# Calibrating transfer scores

## Why

`TransferData` returns `prediction.score.max`, a similarity between the query cell
and the winning reference label. It is not a probability: the same score means
different accuracy for different references, label granularity and dataset size.
In the 2026-12 run a score of 0.5 corresponded to 42-56% accuracy across the four
references, while 0.8 corresponded to 79-91%. A fixed score cutoff therefore
misstates confidence.

## Design

1. Split each reference into a stratified holdout by label: 20% of cells, with any
   label of fewer than five cells kept entirely in training.
2. Map the holdout back to the remaining 80% with the same settings as the query
   transfer (`pda_map_reference`).
3. Record `score` and `correct = predicted == published label` per held-out cell.
   Save the pairs; they are the calibration table.
4. Fit one isotonic curve per reference and apply it to the query scores.

The holdout reference is 80% of the cells the query is mapped to, so the query
estimate is, if anything, slightly conservative. A five-fold split would tighten
the curve at five times the cost; use it when the numbers support a claim rather
than an exploration.

## The isotonic fit

`stats::isoreg` minimises the squared error subject to a non-decreasing fit. Its
returned `yf` is in **sorted-score order** while `x` stays in the input order, so
pairing `x` with `yf` directly interpolates noise. Sort the scores first:

```r
pda_iso <- function(score, correct) {
  iso <- isoreg(score, correct)
  xs <- sort(score); ys <- iso$yf
  keep <- !duplicated(xs, fromLast = TRUE)
  approxfun(xs[keep], ys[keep], method = 'constant', rule = 2, f = 0)
}
```

`rule = 2` clamps beyond the observed range, so a query score outside the holdout
range takes the nearest observed accuracy. A reference with no errors on holdout
calibrates to 1; that reflects the easy labels, not certainty.

## Applying it

- Calibrate each reference separately; never pool references with different label
  granularity.
- A reference is *confident* for a cell when its calibrated precision reaches the
  target. The target is Ethan's decision; 0.7 was accepted for the 2026-12 run,
  implying 71-80% accuracy per reference.
- The cell's support is the number of confident references. `uncertain` means no
  reference reaches the target; do not report it as a novel state, only as
  unsupported.
- Report the fraction of cells at each support level, and the clusters where
  uncertainty concentrates.

## What it means

Calibration measures **internal consistency with the reference's own labels**:
given that a cell belongs to a class the reference defines, how often is the
transferred label that class? It does not measure whether a tumour cell has a
normal counterpart, and a broad reference can be confidently wrong. Two
references can each be confident and use different words, because their
vocabularies are not harmonised; the support count is not cross-vocabulary
agreement.

Accuracy is also easier to reach when labels are broad. A 17-label reference with
large `derived-broad` classes will calibrate higher than a reference with many
fine subtypes. Compare calibration only within a reference, not between them.

## Observed values, 2026-12

| Reference | Holdout | Accuracy | Accuracy at score >= 0.5 | Precision at 0.7 | Precision at 0.8 |
|---|---:|---:|---:|---:|---:|
| Dillon | 19,770 | 0.90 | 0.93 | 0.80 | 0.86 |
| Marques | 2,531 | 0.96 | 0.97 | 0.72 | 0.91 |
| Michki (type II) | 800 | 0.89 | 0.90 | 0.71 | 0.79 |
| Nguyen | 5,871 | 0.95 | 0.95 | 0.77 | 0.83 |

At the 0.7 target, 1.8% of the 36,950 tumour cells had no confident reference and
66% had at least three; at 0.8 the same counts were 7.1% and 39%. The same
clusters stayed least supported at both targets, which suggests the difficulty is
in the clusters, not in the cutoff.

## Alternatives

- Binned accuracy (ten score bins) avoids the step function and is easier to read,
  but has few points and unstable tails.
- Platt scaling fits a two-parameter logistic; it assumes a shape that the data
  may not follow.
- Leave-one-sample-out holdout is better when samples, not cells, are the unit and
  batch structure matters.
- A permuted-label null shows how much accuracy is label structure rather than
  neighbourhood structure.

## Limits

The curve is estimated on one random split and inherits its sampling error,
especially for small references. It says nothing about labels absent from the
reference, and nothing about agreement between references.
