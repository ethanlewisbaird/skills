# Method notes and observed status

Triage only. A status here is evidence from the Dec25 Xenium run, not a universal
ranking; re-check the scale, target and parameters on a new dataset. The method,
target and parameters are Ethan's decisions.

## Status on Dec25 Xenium

| Method | Target | Observed result | Status |
| --- | --- | --- | --- |
| Cellpose cpsam | nucleus | 1 µm/px: 5,024 cells; 0.5 µm/px d=30: 73,256; 0.5 cpm1: 99,697; full-res tiled: 151,251 cells, 86.5% capture, 0.947/0.945 median purity/recall | validated |
| Proseg | whole cell | 130,980 cells, 51.3 M assigned, 99% of its input; 0.57 purity vs the nuclear default | plausible; target mismatch |
| Segger | whole cell | 163,591 cells, 68% capture; transcript assignment not preserved in the bundle | plausible; cannot be scored on capture |
| Baysor v3 | whole cell | 116,739 cells, 51.3 M assigned, median 97 tx/cell | plausible |
| Baysor v1 | whole cell | 37,294 cells, mean 1,372 tx/cell; giant merged regions | rejected |
| BIDCell | whole cell | 1 mm² pilot works: 5,450 cells, 44.4% capture, median purity/recall 0.891/0.991; full-ROI prediction interrupted after 184/112,158 patches | pilot-scale; full ROI not viable on 60 GB |
| ComSeg | whole cell | 2,489 cells from the original run; 250 µm/20 GB/30 min pilot: 2/16 tiles timed out, 1/16 produced | not viable at this density without a smaller-tile pilot |
| Bering v4 | whole cell | 2,284,223 cells, median 12 tx/cell, convex-hull area ~1 µm²; image-free from scratch | rejected |
| DeepCell Mesmer | nucleus | 116,362 cells at 1 µm/px; nuclear-only (membrane channel zero) | plausible as nuclear |
| Mediar | cell | 66 cells; human breast model | out of domain |
| CellOType | cell | 1,717 cells; TissueNet human model; XR OOM | out of domain |
| points2regions | region | region mask, not cells | segmentation-free |
| SSAM | region | density regions, not cells | segmentation-free |

## Cellpose

Pipeline: `methods/cellpose/run_pipeline.py`, `segment.py`, `to_xenium.py`.

- Cellpose-SAM (`cpsam`) is trained on objects roughly 7.5–120 px, mean 30.
  `diameter` sets the resize factor; `diameter=12` on a 255 MP image upsampled
  2.5× and was OOM-killed. `diameter=30` at native scale avoids the upsample.
- For full resolution, tile 4096 px with 256 px overlap, run each tile at
  `diameter=30`, keep the core and offset labels. The Dec25 mask had 188,508
  labels; 37,323 were ≤2 px and were dropped by contour extraction, leaving
  151,251 cells.
- At 0.5 µm/px, `cellprob=-1.0`, `flow=0.7`, `diameter=30` gave 99,697 cells and
  78.6% capture; `cellprob=0.0` gave 73,256 and 49.3%. The sweep saturated near
  100 k; lower thresholds merged rather than recovered nuclei.
- Cellpose on DAPI is a nucleus segmenter. Do not call the output whole cells
  without an expansion step.

## BIDCell

Pipeline: `methods/bidcell/run_pipeline.py`; config in `assets/bidcell_config_template.yaml`.

- `fp_ref` is single-cell rows: gene columns plus `ct_idx` (integer),
  `cell_type` (name) and a third metadata column such as `dataset`. Preannotation
  reads the last three columns positionally; training looks up `ct_idx` and
  `cell_type` by name. The averaged signature matrix is not a valid reference.
- Marker CSVs are label × gene matrices (top/bottom deciles; remove genes shared
  by more than a third of labels).
- Preannotation computes a full Spearman correlation matrix between reference
  cells and each query chunk. A 64k-cell reference is O((64k + chunk)^2) and
  exhausts RAM; use a stratified ~3k reference with at least 20 cells per label.
  With 3,061 reference cells, six workers on 76,580 query cells used about 12 GB
  in total.
- At 0.5 µm/px the ROI DAPI is 13,340 × 19,134. BIDCell's default patch
  thresholds (24,000 × 32,000) are larger than the image, so it processed the
  whole 255 MP image and was killed. Set `nuclei.max_height` and `max_width` below
  the image dimensions (6000 → 12 patches).
- The nuclei expression matrix includes every feature in the transcript table,
  including `UnassignedCodeword_*` columns. The reference and both marker
  matrices must contain every one of those gene columns. Add zero columns for
  controls or filter them before preprocessing; otherwise preannotation stops
  with a KeyError after the expensive steps have completed.
- At 0.5 µm/px the ROI generates 112,158 patches. Full-ROI prediction did not
  complete on a 60 GB host (it was interrupted after 184 patches by a host
  reboot). Test a 1 mm² crop or a coarser image before attempting the full
  section; keep the trained checkpoint.
- Training stops when the patch dataloader is exhausted (1,320 steps on the
  1 mm² pilot), so `testing_params.test_step` must name an existing checkpoint
  (1000), not the requested 4000. The pilot produced 5,450 cells and 2.14 M
  assigned transcripts; capture 44.4%, median purity/recall 0.891/0.991, and
  marker coherence 0.653 (97.1% above the null). The pilot region differs from
  the full ROI, so its marker coherence is not directly comparable to the
  full-ROI methods. The transcript map can be one pixel larger than the DAPI;
  pad the DAPI (2002 for a 2000-pixel crop) rather than changing coordinates.
- A combined reference must keep atlas labels separate (normal atlas vs tumour
  clusters); do not pool a tumour-only dataset with a whole-body atlas.

## Proseg

`methods/proseg/run_pipeline.py` runs `proseg --xenium` with 1000/500/100 samples.
On the Dec25 ROI it read 51.86 M transcripts and assigned 51.33 M; 130,980 cells
with ≥5 transcripts. It is a whole-cell method; comparing it with a nucleus-derived
default gives low purity by construction.

## Segger

`methods/segger/run_pipeline.py` trains a GNN on graph tiles (100 epochs, 1 device).
The Dec25 run produced 163,591 cells and 68% capture. Keep the
`predict/.../transcripts_df.parquet` and the converted assignment; a bundle alone
does not preserve enough to rescore capture.

## Baysor

`methods/baysor/run_pipeline.py` supports `--use-prior` and `--scale`. Version 1
produced 37,294 cells with a mean of 1,372 transcripts per cell and a long merged
tail; version 3 produced 116,739 cells, median 97. Check the per-cell count
distribution, not only the cell count.

## Bering

`methods/bering/run_pipeline.py` prepares Leiden classes and trains the graph
model. The Dec25 v4 run passed `image=None`, trained from scratch with four
windows per class and produced 2.28 M cells; its convex-hull polygons had a median
area of 1 µm². Use the image/pretrained path and inspect cell count and geometry
before accepting.

## ComSeg

`methods/comseg/run_pipeline.py` tiles the ROI (default 500 µm, 50 µm overlap).
The original run killed tile workers at 10 GB RSS or 900 s; the 2,489-cell result
was the survivor set. A 1 mm² pilot with 250 µm tiles, 20 GB RSS and 1800 s per
tile still timed out on 2 of 16 tiles and produced one tile result before the 2 h
Slurm limit (job 46677). ComSeg is not viable at this transcript density with
these settings. A 100 µm pilot on a much smaller region is the remaining test;
otherwise retire it.

## DeepCell Mesmer

`methods/deepcell/segment.py` passes DAPI as the nuclear channel and zeros as the
membrane channel, so it returns nuclei. It takes `image_mpp`; at 1 µm/px it found
116,362 nuclei. The Dec25 GPU box had TF 2.8 without `libcudnn.so.8`, so it was
CPU-only; check the runtime before scheduling a full-resolution run.

## Mediar and CellOType

Both are pretrained on human/mouse tissue and produced 66 and 1,717 cells on fly
tissue. Do not treat the low counts as a parameter problem without a same-species
model; retire them unless an appropriate model exists.

## Segmentation-free methods

`points2regions` and SSAM assign regions or spots from transcript density, not
cells. Their matrix is region × gene. Do not score cell purity, cell count or
median transcripts per cell against a cell reference; evaluate coverage, region
size, density and marker coherence at the region level.
