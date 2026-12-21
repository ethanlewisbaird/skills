# Methods for the nanoCT 3D epigenetic landscape

This skill was extracted from the completed 2026-12-17 regional 3D landscape run and its predecessors. The validated run record is
`5kb_scglue/binlinks/merged01/bivalency/epigenetic_landscape_kv_enhancers/logs/2026-12-17_region_3D_summary_2L_8822257_8822506.md`
under the project root `/home/ebaird/nanoCT`. All paths below are relative to that project root unless absolute. The validated output directory was initialized as its own Git repository at commit `c6fceefbc05cd90acdb43604ad8e58d30bd43e97`.

## Validated reference inputs

| Input | Relative path | Shape / role |
| --- | --- | --- |
| RNA object | `5kb_scglue/binlinks/data/scglue_binlinks_rna_revtrans_r0.6.h5ad` | 43,777 RNA cells x 4,756 genes; `obsm/X_glue` (20-d), `obsm/X_umap` (2-d), `obs/nCount_RNA`, gene symbols in `var/_index`; `X` and `layers/counts` contain raw integer counts for the measured genes. |
| Chromatin object | `5kb_scglue/binlinks/merged01/data/scglue_binlinks_chrom_merged01.h5ad` | 16,079 chromatin cells x 11,672 bins; `obsm/X_glue`; `obs/rna_label_transfer` labels `0`–`14` retained (16,075 cells; four excluded). |
| H3K27ac fragments | `20260522.nanoCT/nanoscope_run/Vasso_nanoCT_nanoscope/H3K27ac_TCGCAAGT/cellranger/outs/fragments.tsv.gz` | Cell Ranger fragment table with tabix index; column 4 is the barcode. |
| H3K27me3 fragments | `20260522.nanoCT/nanoscope_run/Vasso_nanoCT_nanoscope/H3K27me3_GAGCACTT/cellranger/outs/fragments.tsv.gz` | Same format. |
| Completed run output | `5kb_scglue/binlinks/merged01/bivalency/epigenetic_landscape_kv_enhancers/` | Archived HTMLs, scripts, validator and run record used for the known-answer reproduction. |

The RNA object's `X` was checked to equal `layers/counts` on its leading sparse rows; it must not be treated as already normalised. The RNA library size is `obs/nCount_RNA` (genome-wide counts before the 4,756-gene subset), and the approved RNA panel is `log1p(counts / library_size * 1e4)`. For a replacement object, verify the counts scale and library column before use.

## Approved settings (Ethan, 2026-12-17)

| Element | Approved value |
| --- | --- |
| Coordinates | 0-based half-open `[start, end)`; CSV columns `name,chrom,start,end` plus optional `rna_gene`; direct form `chrom:start-end`. Optional `chr` prefix is normalised for the fragment query. |
| kNN transfer | Fit on chromatin `X_glue`, query RNA `X_glue`, Euclidean k=5; inverse-distance weights `1/(distance + 1e-6)`, row-normalised. |
| H3K27ac / H3K27me3 panels | Transfer raw per-cell fragments over the region to RNA cells with the shared kNN weights. These panels are coverage-like transferred raw counts, not log CPM. |
| EP | Per chromatin cell: `log1p(ac / (total_ac/1e6 + 1e-8)) - log1p(me3 / (total_me3/1e6 + 1e-8))`, using genome-wide per-cell fragment totals. |
| EP shrinkage | Shrink each chromatin cell's EP toward its `rna_label_transfer` cluster mean with weight `n/(n+k)`, where `n = ac_fragments + me3_fragments` at the region and `k=3.0`; then transfer the shrunken EP with the same kNN weights. |
| Chromatin labels | Retain `rna_label_transfer` labels `0`–`14`; record retained/excluded counts. |
| Surface | 350x350 UMAP grid, Gaussian `sigma=2.2`, coverage mask from smoothed occupied-bin indicator `> 0.15`; bin mean then smooth as in `sheet_on_umap`. |
| H3K27ac colour | High = red (`Reds`), limits `0` to 95th percentile of finite surface values. |
| H3K27me3 colour | High = blue (`Blues`), limits `0` to 95th percentile of finite surface values. |
| EP colour | `RdYlBu_r`: high ac = red, low ac = blue; fixed limits `-0.05` to `0.05`. |
| Optional RNA | Only when a row supplies `rna_gene`; resolve case-insensitively and uniquely against RNA gene symbols; use `log1p(counts / nCount_RNA * 1e4)`; grid with the same surface settings; `Greens` from `0` to 95th percentile. Omit the panel when no gene is supplied. |
| Panels | Three required 3D panels (`H3K27ac coverage`, `H3K27me3 coverage`, `H3K27ac - H3K27me3`) and optional fourth `RNA expression (<gene>)`. |

These are approved settings for this skill version. A changed object, label set, normalisation, grid, smoothing or palette is a new decision for Ethan.

## Worker recipe

The helper module `scripts/landscape_3d.py` is pure computation and reads no research object. Use **persistent-analysis** to verify or recover the worker and run this sequence inside the persistent interpreter:

1. Resolve region inputs first with `parse_region_spec` / `read_regions_csv` and validate all rows before loading objects.
2. Load the RNA and chromatin objects once in the worker, record their shapes, obs names, var names and label set, and filter chromatin cells to `rna_label_transfer` in `0`–`14`. Build the `k=5` kNN mapping with `sklearn.neighbors.NearestNeighbors` on filtered chromatin `X_glue` queried on RNA `X_glue`; pass distances to `inverse_distance_weights`.
3. Scan both fragment files once with `fragment_totals` to obtain genome-wide per-cell totals; align totals and fragment counts to the retained chromatin barcode order using `count_fragments`.
4. Run `barcode_overlap` for both fragment tables against chromatin barcodes; record the overlap fraction. Check that the RNA object's `X_umap` has finite coordinates for every RNA cell.
5. For each region, construct arrays in chromatin barcode order and call `compute_ep`, `shrink_to_cluster_mean`, `transfer_to_rna` and `sheet_on_umap`. For an optional RNA gene, extract the gene column from RNA counts, normalise with `log_normalise_counts` using `obs/nCount_RNA`, and grid the RNA vector.
6. Render with `render_landscape_html`, then verify the saved file with `panel_trace_summary`. Write the manifest and run record from the returned arrays and metadata.

If the legacy HDF5 metadata is unreadable through the installed `anndata`, read the same HDF5 `obs`, `var`, `obsm`, `X` and `layers` arrays inside this persistent worker with `h5py`; do not replace or rewrite the accepted object. If the assigned compute node does not mount `/data`, stage the required objects and fragment files to a node-visible directory and record the staging path. Copy finished HTML, manifest and run record back to the intended output directory and remove staging after verification.

## Observed gotchas encoded in the helper

- Fragment files use chromosome names without `chr` (for example `2L`), while metadata or user input may include `chr`; the helper normalises the prefix for the tabix query and checks the contig exists.
- Old scripts sometimes caught `pysam` errors and returned empty counts, making a wrong chromosome look like zero signal. `count_fragments` now raises on a missing contig, unreadable index or malformed line; only a valid interval with no fragments returns `{}`.
- Barcode tables can differ by suffix/version; `barcode_overlap` rejects zero overlap and duplicate cell barcodes before values are transferred.
- `region_3D_summary.py` in the completed run used the validated raw-count transfer for ac/me3 and shrunk EP; the older `nanoct_landscape_umap_2d_fresh.py` imputed log1p CPM values separately. Do not mix the two conventions for one plot.
- The old combined object's `ac_cov`/`me3_cov` layers are transferred raw counts, not normalised CPM; dense layers also contain NaN for features without a TSS. This skill computes each region from fragments and does not use those layers as a substitute.
- A region with zero fragments or very few fragments is valid; its surface is still built from finite zeros/transferred values and must not be presented as evidence of activity.

## Existing known-answer evidence

The 2026-12-17 run validated the method on the existing `ENH:nvy1` region (`2R:24275290-24275807`) against the archived `nvy1_3D_summary.html`. Recomputed surfaces matched with maximum absolute differences `8.18e-10` (H3K27ac), `7.96e-10` (H3K27me3) and `2.41e-4` (EP; mean `8.13e-8`). For the sparse query region `2L:8822257-8822506`, the run recorded 91 H3K27ac fragments in 89 cells and 60 H3K27me3 fragments in 56 cells; surface ranges were H3K27ac max `0.0291`, H3K27me3 max `0.0403`, EP `-0.0733` to `0.0655`. These are real-data checks of the approved implementation, not evidence of biological activity.
