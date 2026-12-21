# Observed failure modes

Every entry was observed in the 2024 pipeline audit or the 2026 SCENTINEL run.

## Raw counts in the loom

The 2024 notebook exported `GetAssayData(seu, assay = "RNA", slot = "counts")`.
Raw counts make co-expression sensitive to library size; GRNBoost2 then fits
depth, not regulation. Check the loom maximum before inference: log-normalized
CP10K values are below ~15; counts can reach thousands.

## The input is gone or the recorded command cannot run

The 2024 job script pointed to a loom under a deleted
`/home/ebaird/scRNAseqreports` tree and to a `code/pyscenic.py` that did not
exist (the actual script was in `code/extra/`). The retained run could not be
rerun. Keep the loom, its generating script, the exact command and hashes with
the result.

## Unseeded runs and TF-name averaging

Fifty unseeded runs gave 225 distinct regulons; only 4 were in all 50, 18 in
≥80% and 39 in ≥50%. The downstream used the 225-column mean matrix, not the 18
stable regulons, and averaged by TF name. Different target sets for the same TF
were conflated. Seed every run, define the unit as (TF, sign, target set) and
apply the consensus before downstream analysis.

## A small gene set makes the rank threshold inert

The 2024 loom had 5,000 genes and cisTarget used the default rank threshold
5,000, so every gene was within the threshold. The same loom contained only 376
of 841 TFs. Use the full gene universe where possible and report the coverage.

## One run is not specific

In the 2026 run, the real 2,200-cell pilot gave 308 modules from 102 TF/sign
units; the same pilot with each gene's values shuffled across cells gave 370
modules from 112 units. Shuffling TF–target pairs in the full seed-42 network
reduced 272 modules/101 units to 172/74, but did not eliminate them. Motif
enrichment alone is permissive. The real seeds 42 and 43 shared 69 of 128 units
with median target-set Jaccard 0.40, so real runs are more reproducible than the
controls, but only the consensus should be interpreted.

## The permuted consensus is not zero

Five permuted pilot runs with the same rule gave 65 regulons at ≥3/5 and ≥10
targets, 21 at 5/5 and ≥10, and 5 at 5/5 and ≥20. A 3/5 rule is a stability
filter, not a false-discovery-rate control. Report the null at the chosen
threshold and prefer a stringent set for primary claims.

## Large regulons with unstable target sets

Some units appear in all five runs but their target sets differ between runs.
In the 2026 run, `br(+)` had 570 targets and median Jaccard 0.07. Presence
across runs does not guarantee a stable target set; report the Jaccard and do
not treat low-Jaccard regulons as high confidence.

## AUC in a counts slot

`CreateAssayObject(counts = t(auc_matrix))` puts continuous AUC values in the
counts slot. It can plot, but it mislabels the data and invites count-based
assumptions. Keep AUC in its own matrix or a dedicated assay with the correct
layer.

## Condition and batch are the same factor

In the 2026 design, wRi was sep25-only; Syp, HmgZ and Eip93F were mar26-only;
only pros had samples in both batches. The pros pair correlated at r = 0.972
with median absolute difference 0.004, but its 95th percentile was 0.027 and its
maximum 0.13, comparable to the largest genotype effects. Cell-level p-values
would be pseudoreplication. Use descriptive effect sizes and a same-genotype
batch pair as the control.

## Library size and source

Thirteen of 60 regulons correlated with library size at |rho| > 0.2
(`klu(+)` 0.35, `Six4(+)` 0.48). Atlas-minus-query activity was centred on zero,
which is reassuring for source, but depth-driven activity remains a caveat.
Check both before calling a shift biological.

## Plotting a q99 limit censors the top cells

`sc_feature_style(limits = c(0, q99))` with the default `oob` censors values
above the limit to `NA`, which renders the most active cells grey. Pass
`oob = scales::squish` so the top values saturate at the high colour.

## Data-frame row mismatch in RSS tables

The RSS matrix is clusters × regulons. Writing
`data.frame(regulon = regs, rss)` fails with "arguments imply differing number
of rows" when the cluster count differs from the regulon count. Transpose the
matrix: `data.frame(regulon = regs, t(rss))`.

## ctx parsing

The ctx CSV has three header rows and a `TargetGenes` column that is a Python
literal list of tuples. Read with `skiprows=3, header=None`; derive the sign
from the `Context` column, not from the TF name.
