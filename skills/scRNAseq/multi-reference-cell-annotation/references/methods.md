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
- `TransferData` returns the predicted fine label and a maximum score. The score
  is a similarity score, not a calibrated probability.
- Keep the reference and query objects unchanged; map on copies.

## Consensus

The consensus is the modal fine call across references for each cell. The
agreement count is the number of references giving that call. Ties are broken by
the order returned by `sort(table(...))`; state the tie rule in the analysis.
Cluster majorities are computed per reference and for the consensus, with the
within-cluster fraction. A per-dataset consensus is a vote among reference
vocabularies; it is not independent evidence.

## Figure construction

- Heatmap: rows are clusters in numeric order, columns are references plus the
  consensus, fill is the coarse call, tile text is fine call and fraction. Use a
  categorical palette with one colour per coarse category, never a continuous
  scale.
- UMAP: use the accepted query coordinates; do not refit. Two panels: consensus
  coarse call and the agreement count. A categorical palette is used for both;
  the agreement panel keeps a legend.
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
| Per-reference calls split systematically by dataset | report the consensus with the disagreement; do not present it as independent agreement |
| Region mismatch (VNC or optic lobe vs brain tumour) | label the reference as regional sensitivity, not ground truth |
| `FindTransferAnchors(normalization.method = NULL)` | use `'LogNormalize'`; `NULL` is rejected |
| Merged Seurat object exposes `counts.Sample1`, `counts.Sample2` | `JoinLayers()` before extracting counts |
| `Assay5` has no `@counts` slot | `LayerData(obj, assay = 'RNA', layer = 'counts')` |
| 10x `ReadMtx` fails on a gene name with an apostrophe | sanitise the features file or replace the quote |
| Raster UMAP is pale at default resolution | `raster.dpi = c(1500, 1500)` and a larger point size |
| Pandas string dtype breaks a NumPy comparison | convert with `.astype(str).to_numpy()` |

## Limits

The helper tests check consensus arithmetic, parsing, plotting return values and
column validation. They do not establish that a reference label is correct, that a
region is appropriate or that the consensus is biologically meaningful. Those are
analysis decisions, not software tests.
