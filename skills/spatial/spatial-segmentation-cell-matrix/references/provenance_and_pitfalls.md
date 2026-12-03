# Provenance and observed pitfalls

Every item below was observed on the Dec25 Xenium run or its benchmark bundle.
That is why it is a rule. A branch not listed here is unvalidated, not implicitly
safe.

## The shared bundle transcript table is not the platform default

The benchmark bundle's `transcripts.parquet` held 195,843,292 rows but only
130,980 cells, exactly Proseg's output, while the raw table had 466,110 Xenium
cells. A method import replaced the shared `cell_id` column.

Check: compare unique cell IDs and assigned counts against the raw platform table
before using any shared transcript file. Keep the raw table and the per-method
assignment. Rebuild the bundle from those, not from the shared table.

## Denominators

The summary table used the full experiment (134,117,059 gene QV≥20 transcripts)
instead of the ROI (52,410,648). Proseg's own log reported 51,333,436 / 51,857,260
= 99%, while the table reported 38.3%. Cell density used a whole-slide area and
was 3.4× too low. Recompute capture and density from the ROI bounds and record
both the numerator and denominator.

## Image scale

Cellpose found 5,024 cells at 1 µm/px, 99,697 at 0.5 µm/px and 151,251 at full
resolution. The 1 µm image made nuclei 4–6 px, at the bottom of the model's
7.5–120 px range. Do not treat a low count as a method failure before checking the
object size in pixels.

## Whole-image upsampling

Cellpose `diameter=12` on a 255 MP image resized the whole image 2.5× and was
killed (exit 137). Tile at native scale (4096 px, 256 overlap) and keep the core.
The same principle applies to any model that resizes before tiling.

## BIDCell patch thresholds

At 0.5 µm/px the ROI DAPI was 13,340 × 19,134, smaller than BIDCell's default
24,000 × 32,000 patch thresholds. Because the affine scale was 1.0, BIDCell
processed the whole image and was killed. Set `nuclei.max_height` and `max_width`
below the image dimensions (6000 gave 12 patches) and confirm the log says
"Segmenting DAPI patches".

## ComSeg tile caps

The original pipeline killed tile workers at 10 GB RSS or 900 s. With 500 µm
tiles and ~164 k centroids, most tiles were killed; 2,489 cells was the survivor
set, not a segmentation. The caps are now `--max-rss-gb` and `--tile-timeout`.
Use smaller tiles (250 µm), two workers, 20 GB and 30 min, and pilot on 1 mm²
before the full ROI.

## Tiny mask labels

The full-resolution Cellpose mask had 188,508 labels; 37,323 were ≤2 px and were
dropped by contour extraction, leaving 151,251 cells. Report both numbers. A
filter is acceptable; an unrecorded loss is not.

## Explorer polygons from the mask

The full-resolution Cellpose mask retained 151,251 cells, but only 149,184 had at
least one assigned transcript. The first polygon file kept all 151,251; the
deliverable removed the 2,067 empty labels. The corrected 149,184-feature geojson
was 599,014,236 bytes (md5 `67bbb2473a6e6daf730385921e68901e`), 4.4 MB smaller
than the 603,391,111-byte unfiltered file, and the shared features were
byte-identical. Record the mask label count, the polygon feature count and the
md5 together. A feature count that differs from the assigned-cell count is a
packaging error, and a polygon file left in the workspace can be the stale one.

## Method transcript tables are ROI-local, cells are section coordinates

The Xenium converter shifts cell centroids and boundary vertices into whole-section
coordinates but leaves the method's `transcripts.parquet` in ROI-local coordinates.
Joining the two without adding the ROI origin from `subset_offsets.json` displaces
every polygon by hundreds of microns, and because tissue fills the frame the
resulting overlay still looks plausible. On the Dec25 section the offset was
(695.85, 256.23) um. Verify any coordinate join by comparing each cell's
transcript mean with its stored centroid and requiring a median offset near zero;
the Explorer bundle is not affected because its polygons, cells and transcripts all
come from one frame.

## Importing nuclei needs a nucleus polygon set in the base bundle

`xeniumranger import-segmentation --nuclei` reads the *base* bundle's
`cells.zarr.zip` and selects the polygon set named `nucleus`; a method bundle
written by an earlier cell import has only a `cell` set and fails in
IMPORT_NUCLEAR_SEGMENTATION_DATASET with `ValueError: 'nucleus' is not in list`.
Passing GeoJSON nuclei does not help, because the mask shape comes from the base.
To show the platform's nuclei and default cells, assemble the bundle from the
platform's own `cells.zarr.zip` (it carries `nucleus` and `cell` sets and the
measured counts) instead of re-importing, which would recompute the counts. An
import can only be used if the base zarr is first replaced with one that has both
sets.

## Worker-written bundles can be unreadable to Explorer

An Explorer pointer written by a persistent worker inherits that process's umask:
the Dec25 Baysor pointer came out mode 600 inside a 700 directory and Xenium
Explorer reported "Could not read ... the file may lack access permissions", while
the JSON itself was valid. Set the method directory to 775 and every shipped file
to 664 after writing, and check the finished bundle with
`find <bundle> ! -perm -o=r` before handing it over.

## import-segmentation needs a full run, not a pointer bundle

`xeniumranger import-segmentation --xenium-bundle` validates that the base
directory contains `metrics_summary.csv`, `cells.zarr.zip`, `experiment.xenium`
and `analysis_summary.html`. A consolidated pointer bundle has none of these and
fails within seconds in XR_SETUP_INPUTS. Rebuild a scaffold: symlink the
morphology, transcripts, focus images, aux outputs and gene panel from the shared
bundle, copy the cell and analysis files from any finished import of the same
section, and write an `experiment.xenium` plus a two-row `metrics_summary.csv`
holding run identity only. The import computes the segmentation metrics and merges
them over the base, so check the finished pointer reports the new method's cell
count rather than the scaffold's. Xenium Ranger also renames imported cells to its
own style; keep the emitted `cell_id_map.csv.gz` with the method so the bundle can
be joined back to the assignment and matrix IDs.

## Standalone Explorer imports copy the shared payload

`xeniumranger import-segmentation` writes a standalone `outs` with fresh copies of
morphology.ome.tif, transcripts.zarr.zip and morphology_focus, even when imported
against a bundle. The Cellpose full-res and core-only Segger imports created 27 GB
and 25 GB standalone copies beside a 35 GB shared benchmark bundle. Consolidating
each method's cells zarr, feature zarr and analysis files into
`benchmark_bundle/<method>/`, writing root pointers, and deleting the standalone
directories reduced the footprint to the 35 GB shared payload plus 118 MB and
79 MB method directories. Verify every pointer path resolves before deletion.

## Degenerate polygons

Bering's convex-hull polygons had a median area of 1 µm² despite a 2.28 M cell
count; the assignment and the boundary conversion were both wrong. Check median
cell area and the per-cell transcript distribution before accepting a method.

## Sparse pivot NaNs

A gene × cell pivot fills missing pairs with null. Converting that to a dense
array produced NaNs, and `x.sum(0)` then returned zero for every gene. The marker
validation looked like "0 genes with counts" until the nulls were filled with 0.
Use `fill_null(0)` (or the equivalent) and assert finite values before metrics.

## JPEG2000 image codec

Xenium DAPI is JPEG2000. `tifffile` raised "requires imagecodecs". Installing
`imagecodecs` was not enough in a long-running interpreter because tifffile had
cached the fallback `_imagecodecs`. Reload `tifffile.tifffile` (the implementation
module), not just the package, or start a fresh worker.

## Out-of-domain image models

Mediar and CellOType are trained on human/mouse tissue and produced 66 and 1,717
cells on fly tissue. A low count is not a parameter problem if the model has never
seen the species. Record the training domain and retire the method unless a
same-species model exists.

## Method provenance

The bundle directory named `bidcell_v3` was indistinguishable from DeepCell
nuclei: 96.6% of centroids within 1 µm, 116,357 vs 116,362 cells. Directory names
are not evidence. Check the assignment, centroids, mask and parameters, and keep
the run log.

## Matrix and metadata checks

Before writing the matrix:

- transcript IDs unique in the assignment;
- every matrix row ID present in the assignment;
- counts sum to the assigned transcript total;
- no NaN or negative values;
- sample and cell metadata joins preserve order and IDs;
- the matrix orientation is cells × genes (or the documented transpose).

Run the same checks on the platform import files. A matrix that passes shape checks
can still be wrong if the assignment was wrong; these checks catch packaging, not
biology.
