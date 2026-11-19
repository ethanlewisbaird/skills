# Evidence and anchors

Read this at the evidence inventory and again when choosing a model class. The
ladder ranks what each source can establish, not how easy it is to compute.

## The evidence ladder

| Tier | Evidence | Direction comes from | Establishes | Cannot establish |
| --- | --- | --- | --- | --- |
| T1 | heritable barcode, mtDNA variant, CNV | shared ancestry | clone membership | which clone is older without a time axis |
| T2 | two or more labelled time points, replicated | real time | temporal order | ancestry when both states coexist at every time |
| T3 | spliced and unspliced counts | fitted kinetic model | per-cell future tendency | ancestry at steady state or at low intron coverage |
| T4 | pseudotime or graph order | the supplied root | ordering along a manifold | orientation |
| T5 | marker and programme similarity | prior biology | descriptive continuity | ancestry |

T4 without a root has no direction. T5 never orients an edge. Both can support
the audit and the descriptive claim; neither supports "descends from".

## What each method class assumes

- **Kinetics.** Per-gene transcription, splicing and degradation rates are
  estimable, and the sampled cells span the induction or repression phase. Low
  intronic coverage violates this and shows up as a small velocity-gene count.
- **Pseudotime.** The manifold is a connected graph and distance from the root is
  monotone in developmental time. Branch points are the weak region: two
  trajectories leaving a progenitor are equidistant by construction.
- **Optimal transport and time kernels.** Consecutive time points are comparable
  after normalisation and the cost function is meaningful across them. Requires
  replicate time points, not one.
- **Clonal.** Barcodes are heritable, unique enough to resolve the clone scale of
  interest, and not saturated. Dropout and collision set the resolution.

Benchmarks show method choice is scenario-dependent and that methods are
complementary rather than rankable (Saelens 2019, 45 methods across 110 real and
229 synthetic datasets). A second method is evidence about robustness, not a vote.

## Diagnostics to report before fitting

Kinetics:

| Quantity | Why it matters |
| --- | --- |
| genes fitted / genes tested | coverage of the model |
| velocity genes retained | effective signal |
| non-NaN velocity fraction | whether the fit converged |
| spliced and unspliced totals per cell | whether introns were captured at all |
| agreement between steady-state and dynamical | whether the model is identifiable here |
| fit likelihood distribution | whether per-gene fits converged |

A dataset with a small velocity-gene fraction and disagreeing models cannot carry
a kinetic arrow. Recomputing preprocessing will not create intronic reads.

Pseudotime:

| Quantity | Why it matters |
| --- | --- |
| root cluster and its marker support | the entire orientation |
| terminal states and their support | the other end of the arrow |
| pseudotime distribution per cluster | overlap means no order |
| stability under root perturbation | whether the ordering is a manifold property |

## Anchor design

An anchor is an independent fact that fixes the arrow before the model runs. A
good anchor has four properties:

1. **External.** It comes from prior work, a marker with an established temporal
   role, a barcode, or a labelled time point — not from the embedding under test.
2. **Pre-specified.** It is written into the question card before fitting, with
   the expected direction and the genes or samples that carry it.
3. **Hold-out-able.** The genes carrying the anchor are excluded from the feature
   set, so the fit cannot use them to reproduce the expected answer.
4. **Falsifiable.** Reversing the anchor reverses the predicted direction. If the
   result is unchanged, the anchor is not what drives it.

Anchor categories, weakest to strongest: a marker whose temporal role is
published; a maturity programme scored independently of the fit; a labelled time
point; a heritable barcode.

Record the anchor's source and the reason it is independent. An anchor justified
by the cluster markers that also define the clusters is circular.

## Reading a direction statistic

Define the statistic before seeing it:

```
D(pair) = support(a -> b) - support(b -> a)
```

`support` is the library's transition probability or the normalised directed
flow. Report `D`, both components, and the denominator. A ratio without the
components hides the case where both directions are near zero.

`D > 0` under an anchor is conditional evidence: it says the data are consistent
with the anchor, not that the anchor is correct. Only the battery separates the
two.

## References

- La Manno et al. 2018, *Nature* — RNA velocity.
- Bergen et al. 2020, *Nature Biotechnology* — scVelo and the dynamical model.
- Bergen et al. 2021, *Molecular Systems Biology* — velocity challenges.
- Saelens et al. 2019, *Nature Biotechnology* — trajectory inference benchmark.
- Haghverdi et al. 2016, *Nature Methods* — diffusion pseudotime.
- Street et al. 2018, *BMC Genomics* — Slingshot.
- Setty et al. 2019, *Nature Biotechnology* — Palantir.
- Wolf et al. 2019, *Genome Biology* — PAGA.
- Cao et al. 2019, *Nature* — Monocle 3.
- Lange et al. 2022, *Nature Methods*; Weiler et al. 2024, *Nature Methods* —
  CellRank and CellRank 2.
- Wang et al. 2024, *Nature Biotechnology* — PhyloVelo, lineage-resolved velocity.
- Spanjaard et al. 2018; Alemany et al. 2018; Raj et al. 2018; Biddy et al. 2018 —
  synthetic and CRISPR lineage barcoding.
- Miller et al. 2022, *Nature Biotechnology* — mitochondrial lineage tracing.
