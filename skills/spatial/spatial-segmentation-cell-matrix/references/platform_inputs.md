# Platform inputs and contracts

Read this before writing any matrix. The point is to establish what the transcript
coordinates mean, how the image maps to them, and where the platform's own
assignment lives.

## Xenium (validated)

| File | Check |
| --- | --- |
| `transcripts.parquet` | row count, `feature_name` set, `is_gene`, QV distribution, x/y extent |
| `morphology_focus/ch0000_dapi.ome.tif` | shape, `PhysicalSizeX/Y`, JPEG2000 decode |
| `morphology.ome.tif` | 16 z-planes, DAPI only on the Dec25 run; not a membrane channel |
| `cell_boundaries.parquet` | default cell polygons; may be absent after a bundle is built |
| `nucleus_boundaries.parquet` | nuclear polygons; not interchangeable with cells |
| `experiment.xenium` | Xenium Explorer pointer |
| `gene_panel.json` | panel targets and control codewords |

Coordinates are global Xenium µm. A subset produced by `xenium-subsetter` shifts
transcripts to a local origin and stores the mapping in `subset_offsets.json`:

```json
{
  "x_offset_um": 695.8538,
  "y_offset_um": 256.2309,
  "pixel_size_um": 0.2125,
  "col_offset_px": 3274,
  "row_offset_px": 1205
}
```

The full-resolution DAPI is 0.2125 µm/px. A 1 µm/px `dapi_resized.tif` is a
downsample, not extra data. Regenerate a coarser or finer image from the
full-resolution morphology, and record the crop origin when the image is cropped
to a ROI.

### Recovering the platform default assignment

A shared benchmark bundle can carry a method's IDs in its transcript table. In the
Dec25 bundle, the shared `transcripts.parquet` had 195,843,292 rows but only
130,980 cells, matching Proseg, not the Xenium default. The original table was in
`outs_extras/transcripts.csv.gz`:

- full experiment: 195,843,292 rows, 466,110 Xenium cells, 98.97 M assigned gene
  QV≥20 transcripts;
- ROI: 77,900,249 rows, 164,616 cells, 38,614,722 assigned gene QV≥20 transcripts.

Extract the default by ROI bounds and keep `transcript_id, cell_id, x, y`. Never
write zeros or fill a missing default from a method table.

### Xenium Ranger import

```bash
xeniumranger import-segmentation \
  --id experiment_<method> \
  --xenium-bundle /path/to/bundle \
  --transcript-assignment <method>/segmentation/transcript_assignment.csv \
  --viz-polygons <method>/segmentation/viz_polygons.geojson \
  --localcores 8 --localmem 50
```

Keep the `experiment_<method>.xenium` pointer and the method directory. The
bundle's shared `transcripts.zarr.zip`, `morphology_focus/`, `aux_outputs/` and
`gene_panel.json` are single copies; add a method with the bundle builder rather
than copying the shared payload.

### Image decoding

The Xenium DAPI is JPEG2000-compressed. `tifffile` needs `imagecodecs`. A
long-running persistent interpreter that imported tifffile before the codec was
installed caches the fallback `_imagecodecs`; install the codec and reload
`tifffile.tifffile` (the implementation module), not just the `tifffile` package.

```python
import importlib, imagecodecs
import tifffile.tifffile as tff
importlib.reload(tff)
```

## CosMx (unvalidated)

Check the transcript table's coordinate units, the morphology image pixel size,
FOV stitching, and the platform's cell/nucleus boundaries. The field names and
matrix format differ from Xenium; do not reuse Xenium offsets or assume a 0.2125
µm/px image. Treat every contract item as a hypothesis until one run has been
validated.

## MERSCOPE (unvalidated)

Check the transcript parquet schema, the morphology pixel size, the boundary
table and the cell-by-gene matrix orientation. The same rule applies: no Xenium
defaults.

## Pixel-size gate

| Image scale | 4–6 µm nucleus | Consequence |
| --- | --- | --- |
| 1 µm/px | 4–6 px | below Cellpose-SAM's trained range; severe under-detection |
| 0.5 µm/px | 8–12 px | usable; still small for whole-cell models |
| 0.2125 µm/px | 19–28 px | near the model's mean; full-resolution tiling needed |

Record the scale as µm/px, not as a filename. A file named `dapi_resized.tif` does
not establish its pixel size.
