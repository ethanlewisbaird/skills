# Methods and observed failure modes

## Mixing metrics

For a cell `i` with `k = 30` nearest neighbours in an embedding and dataset
labels `d`, the local inverse Simpson index is

```
iLISI_i = 1 / sum_d p_id^2
iLISI   = mean_i iLISI_i
```

`iLISI` ranges from 1 (no mixing) to the number of datasets (perfect local
mixing). Overall iLISI is confounded by unequal dataset sizes: a cell from the
largest dataset has mostly same-dataset neighbours even when the biology mixes.
The balanced version samples a fixed number of cells per dataset (for example
5,000) before computing neighbours.

The within-label same-dataset fraction restricts the neighbour search to cells
with the same label and present in at least two datasets:

```
same_l = mean_i 1[dataset(neighbour) = dataset(i)]   for i in label l
same   = mean_l same_l                               over labels with >=50 cells/dataset
```

This is the decision metric. A low overall iLISI with a low within-label fraction
is a composition difference; a high within-label fraction is a dataset/batch
effect that a joint atlas cannot remove.

## Mapping settings

- One reference at a time; RNA assay; log-normalisation; 3,000 variable features;
  30 PCs; seed 42.
- Seurat `FindTransferAnchors` with `reduction = 'pcaproject'`,
  `reference.reduction = 'pca'`, `normalization.method = 'LogNormalize'`.
- `TransferData` returns the predicted label and a maximum score. The score is a
  similarity score; calibrate it before calling it confidence.
- Keep the reference and query objects unchanged; map on copies.
- Variable features are selected inside each reference, so the shared set with
  the query is smaller than 3,000. Record the overlap; observed 1,682-2,189 genes.

## Reference subsetting

A reference may mix lineages or regions. Subset it only with a criterion the
paper states, and record the counts:

- Michki type-II: `major_split == 'typeII'` and `label_score >= 0.4` keeps 4,009
  of 6,092 cells; the optic-lobe cells are a different lineage.
- A score-based label uses the argmax of the author's module scores plus a floor;
  the argmax alone always assigns a label, even when every score is low.

## Marker-panel scores

Each panel gene is centred and scaled across all cells in the object, averaged
within the panel, then averaged per cluster:

```
z_gc = (x_gc - mean_g) / sd_g
panel_cl = mean_{g in panel} mean_{c in cluster} z_gc
```

A cluster score above 0 means the panel is expressed above the dataset average.
This is a within-dataset contrast: in a homogeneous population every cluster is
near 0 even when the programme is present throughout. Report `none` when the best
panel is below 0.5, and state that this means no enrichment, not no expression.
Panel genes overlap between stages (`ase` in neuroblast and GMC, `CycE` in
neuroblast and INP), so the top panel is a relative ranking.

## Heterogeneity and provenance

Per cluster and reference, report the modal label, its fraction, and the Shannon
entropy of the label distribution:

```
H = -sum_l p_l log p_l
```

`H = 0` is unanimous; higher values mean mixed calls. A cluster is `mixed` when at
least three references have a top fraction below 0.6, or when the minimum top
fraction across references is below 0.4. Report provenance as the share of cells
using a published label versus a broad fallback, and region as the reference's
anatomical scope with a match flag (brain, VNC, optic lobe, whole CNS).

## Reference distance

A call can be internally consistent yet far from every reference cell, so
calibration is not a novelty measure. Project the query into each reference PCA:
scale with the reference gene means and standard deviations, then multiply by the
reference loadings. Divide the nearest-reference distance by the median
nearest-neighbour distance among reference cells, so ~1 means "as close as
reference cells are to one another". Exact search in 30 dimensions is near brute
force, so use a stratified sample of about 30,000 reference cells and measure the
baseline in the same sample. Record the projection, the sample size and the
ratio; report the minimum ratio across references per cell.

## Figure construction

- Calls heatmap: rows are clusters in numeric order, columns are references, fill
  is the reference. Tile text is fine label and fraction.
- Per-reference label map: one UMAP panel per reference, coloured by that
  reference's own labels. Keep the ten most frequent labels and show the rest as
  grey `other` when a palette would recycle; state the cut.
- Entropy heatmap: sequential scale, 0 is unanimous; print the value.
- Support bars: percent of each cluster by number of confident references, fixed
  qualitative palette, denominator in the subtitle.
- Distance figure: UMAP of the minimum ratio with squished limits, per-cluster
  boxplots, and a cluster-by-reference tile of median ratios.
- Region figure: plot only the rare categories (VNC-only, no confident
  reference); the remainder is the non-VNC share, so a 100% stacked bar wastes
  space.
- Score distributions: boxplots, not violins. Thousands of cells collapse a
  violin into a line, and the question is the low tail.
- Concordance: row percentages of panel top against each reference label, with
  each row summing to 100%; annotate tiles at 5% or more.
- Stability: mean agreement with the full-reference call over repeated 80%
  reference subsamples, as a cluster-by-reference tile; state the seed count.
- Composition across objects: tile of label percent per object, facets per
  reference with free y.
- Dotplots: panel genes in the discordant clusters, house green scale 0-2.5,
  group order fixed numerically.
- Export JPEG at 300 dpi and quality 100; save the plot-ready coordinate and call
  tables.

## Observed failure modes

| Failure | Fix |
|---|---|
| Reference object has clusters but no cell-type column | use published labels or a marker-derived table, with provenance |
| Overall iLISI low, within-label high | report a dataset/batch effect; switch to per-dataset mapping or test a stronger integration |
| Harmony `theta`/`lambda` improves overall but not within-label mixing | stop tuning; the batch is not removed |
| scVI improves within-label only modestly | record the number; do not call the joint atlas usable |
| One reference gives a constant label (all optic-lobe or all VNC GMC) | report it; a constant vote cannot support a subtype |
| Per-reference calls split systematically by dataset | report each call with its disagreement; do not present it as agreement |
| Region mismatch (VNC or optic lobe vs brain tumour) | label the reference as regional sensitivity, not ground truth |
| `FindTransferAnchors(normalization.method = NULL)` | use `'LogNormalize'`; `NULL` is rejected |
| Merged Seurat object exposes `counts.Sample1`, `counts.Sample2` | `JoinLayers()` before extracting counts |
| `Assay5` has no `@counts` slot | `LayerData(obj, assay = 'RNA', layer = 'counts')` |
| 10x `ReadMtx` fails on a gene name with an apostrophe | sanitise the features file or replace the quote |
| Raster UMAP is pale at default resolution | `raster.dpi = c(1500, 1500)` and a larger point size |
| Pandas string dtype breaks a NumPy comparison | convert with `.astype(str).to_numpy()` |
| `isoreg` fitted values paired with its unsorted `x` | `yf` is in sorted-score order; sort the scores before `approxfun` |
| Marker rows bound to clusters by position after a lexicographic factor sort | join by key with `pda_merge_by_cluster` |
| A zero-variance gene slotted into a panel mean as 0 | drop unexpressed genes; padding dilutes the panel |
| A label with fewer than five cells in a stratified split | keep all of it in training; a one-cell holdout cannot be mapped |

## Limits

The helper tests check consensus arithmetic, calibration ordering, panel scores
and key joins. They do not establish that a reference label is correct, that a
region is appropriate, or that a calibrated call is biologically true. Those are
analysis decisions, not software tests.
