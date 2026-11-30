# Method notes and observed status

Triage only. A status here is evidence from the Dec25 Xenium run, not a universal
ranking; re-check the scale, target and parameters on a new dataset. The method,
target and parameters are Ethan's decisions.

## Status on Dec25 Xenium

| Method | Target | Observed result | Status |
| --- | --- | --- | --- |
| Cellpose cpsam | nucleus | 1 µm/px: 5,024 cells; 0.5 µm/px d=30: 73,256; 0.5 cpm1: 99,697; full-res tiled: 151,251 cells, 56.1% of reference-assigned (41.3% of ROI QV≥20), 0.947/0.945 median purity/recall, marker coherence 0.563 | validated nucleus |
| Proseg | whole cell | 130,980 cells, 51.3 M assigned, 99.9% of reference-assigned (73.6% of ROI QV≥20), 0.568/0.617 median purity/recall, marker coherence 0.485 | plausible; high capture, lower purity |
| Segger | whole cell | 163,591 cells, 52.3 M unique after dedup, 87.0% of reference-assigned (64.1% of ROI QV≥20), 0.769/0.766 median purity/recall, marker coherence 0.563; raw CSV has 12.5 M duplicate rows from overlapping tiles | strong whole-cell candidate; rerun core-only |
| Baysor v3 | whole cell | Full ROI 116,739 cells, assignment not kept; 1 mm² rerun with Xenium prior at scale 5: 13,424 cells, 89.0% ROI capture, 99.9% reference-assigned, 0.813/0.914 purity, marker coherence 0.554; scales 10/15 under-segment | strong pilot; full ROI pending |
| Baysor v1 | whole cell | 37,294 cells, mean 1,372 tx/cell; giant merged regions | rejected |
| BIDCell | whole cell | 1 mm² pilot works: 5,450 cells, 44.4% of pilot reference-assigned (39.5% of pilot ROI QV≥20), median purity/recall 0.891/0.991, marker coherence 0.653; full-ROI prediction interrupted after 184/112,158 patches | pilot-scale; full ROI not viable on 60 GB |
| ComSeg | whole cell | 2,489 cells from the original run; 250 µm/20 GB/30 min pilot: 2/16 tiles timed out, 1/16 produced | not viable at this density without a smaller-tile pilot |
| Bering v4 | whole cell | image-free 2.28 M cells (k=3; rejected); image-guided k=30 pilot: 13,579 cells, 87.0% ROI, 97.7% reference-assigned, 0.727/0.777 purity, 0.679/0.796 recall, coherence 0.600 | pilot-valid; full ROI not run |
| DeepCell Mesmer | nucleus | 1 µm full ROI 116,362 cells; 0.5 µm 1 mm² pilot: 9,237 nuclei, 67.0% ROI capture, 75.2% reference-assigned, 0.710/0.836 purity, marker coherence 0.651 | plausible nuclear; full ROI at 0.5 not run |
| Mediar | cell | 66 cells; human breast model | retired (out of domain) |
| CellOType | cell | 1,717 cells; TissueNet human model; XR OOM | retired (out of domain) |
| points2regions | region | region mask, not cells | segmentation-free |
| SSAM | region | density regions, not cells | segmentation-free |

## Dec25 standardized comparison

Capture is reported twice: `capture_of_roi_tx` is matched transcripts divided by
all 52,410,648 ROI QV≥20 gene transcripts; `capture_of_reference_assigned` is
matched transcripts divided by the 38,614,722 transcripts assigned to a Xenium
default cell. The earlier run record used `method_assigned_tx / reference_assigned`
as "capture", which is assignment volume, not matched capture. Do not compare
that number with capture.

| Method | Target | Cells | ROI capture | Reference-assigned capture | Purity (w/med) | Recall (w/med) | Marker coherence |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: |
| Cellpose full-res tiled | nucleus | 151,251 | 41.3% | 56.1% | 0.874 / 0.947 | 0.863 / 0.945 | 0.563 |
| Cellpose 0.5 µm cpm1 | nucleus | 99,697 | 37.2% | 50.5% | 0.787 / 0.918 | 0.886 / 0.941 | — |
| Cellpose 0.5 µm d30 | nucleus | 73,256 | 24.3% | 33.0% | 0.844 / 0.938 | 0.926 / 0.969 | — |
| Proseg | whole cell | 130,980 | 73.6% | 99.9% | 0.565 / 0.568 | 0.659 / 0.617 | 0.485 |
| Segger (dedup) | whole cell | 163,591 | 64.1% | 87.0% | 0.750 / 0.769 | 0.755 / 0.766 | 0.563 |
| BIDCell pilot | whole cell | 5,450 | 39.5%* | 44.4%* | 0.783 / 0.891 | 0.938 / 0.991 | 0.653* |

\* Pilot-region denominator (3,686,912 ROI transcripts; 3,284,509 assigned), not
the full ROI.

## Cellpose

Pipeline: `methods/cellpose/run_pipeline.py`, `segment.py`, `to_xenium.py`.

- Cellpose-SAM (`cpsam`) is trained on objects roughly 7.5–120 px, mean 30.
  `diameter` sets the resize factor; `diameter=12` on a 255 MP image upsampled
  2.5× and was OOM-killed. `diameter=30` at native scale avoids the upsample.
- For full resolution, tile 4096 px with 256 px overlap, run each tile at
  `diameter=30`, keep the core and offset labels. The Dec25 mask had 188,508
  labels; 37,323 were ≤2 px and were dropped by contour extraction, leaving
  151,251 cells.
- At 0.5 µm/px, `cellprob=-1.0`, `flow=0.7`, `diameter=30` gave 99,697 cells,
  50.5% reference-assigned capture (37.2% ROI capture); `cellprob=0.0` gave
  73,256 and 33.0% (24.3%). The sweep saturated near 100 k; lower thresholds
  merged rather than recovered nuclei. The full-res tiled run captured 56.1% of
  reference-assigned transcripts (41.3% of ROI QV≥20), not the 86.5% assignment
  volume reported in the first run record.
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
with ≥5 transcripts. It captured 99.9% of reference-assigned transcripts (73.6%
of ROI QV≥20), with median purity/recall 0.568/0.617 and marker coherence 0.485.
It is a whole-cell method; comparing it with a nucleus-derived default gives low
purity by construction.

## Segger

`methods/segger/run_pipeline.py` trains a GNN on graph tiles (100 epochs, 1 device).
The Dec25 run produced 163,591 cells. The converted assignment had 58.67 M rows
but only 52.28 M unique transcript IDs: 6.12 M transcripts were written to more
than one cell because the graph tiles overlap. Deduplicate by keeping the candidate
cell whose centroid is closest to the transcript (or, better, rerun and keep only
each tile's core). After nearest-centroid dedup there are 52.28 M unique
transcripts, 163,591 cells, median 244 tx/cell, 87.0% reference-assigned capture
(64.1% ROI capture), median purity/recall 0.769/0.766 and marker coherence 0.563.
First-occurrence dedup gives similar capture but lower weighted purity (0.725 vs
0.750). Keep the raw `transcripts_df.parquet` and the converted assignment; a
bundle alone does not preserve enough to rescore capture.

## Baysor

`methods/baysor/run_pipeline.py` supports `--use-prior` and `--scale`. Version 1
produced 37,294 cells with a mean of 1,372 transcripts per cell and a long merged
tail; version 3 produced 116,739 cells, median 97. Check the per-cell count
distribution, not only the cell count.

## Bering

`methods/bering/run_pipeline.py` prepares Leiden classes and trains the graph
model. The Dec25 v4 run passed `image=None` and used `k=3` edges (a memory
workaround), producing 2.28 M cells and a rejected result. The image path now
passes `--image`/`--channels`, uses `edge_image_repr='cnn_embedding'`, pads tile
crops and preserves transcript IDs. `k=3` fragments the graph: 186,776 cells;
`k=10` gives 42,952; `k=30` gives 13,579 against 13,073 Xenium cells, with
0.727/0.777 purity, 0.679/0.796 recall and marker coherence 0.600. The default
`num_edges` is 30. The full ROI was not run: at 52 M spots it would create roughly
1.5 B edges, impractical on a 60 GB host.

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
membrane channel, so it returns nuclei. It takes `image_mpp`; the pipeline now
passes `--pixel-size` through to both Mesmer and the transcript lookup. At 1 µm/px
the full ROI gave 116,362 nuclei; the 0.5 µm 1 mm² pilot gave 9,237 nuclei (67.0%
ROI capture, 75.2% reference-assigned, 0.710/0.836 purity, marker coherence
0.651). The Dec25 GPU box had TF 2.8 without `libcudnn.so.8`, so it was CPU-only;
check the runtime before scheduling a full-resolution run.

## Mediar and CellOType

Both are pretrained on human/mouse tissue and produced 66 and 1,717 cells on fly
tissue. **Retired on 2026-11-30 by Ethan.** Do not rerun them without a
Drosophila model; the bundle copies remain as provenance only.

## Segmentation-free methods

`points2regions` and SSAM assign regions or spots from transcript density, not
cells. Their matrix is region × gene. Do not score cell purity, cell count or
median transcripts per cell against a cell reference; evaluate coverage, region
size, density and marker coherence at the region level.
