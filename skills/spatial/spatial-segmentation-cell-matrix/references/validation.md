# Validation record

## Synthetic tests

Run from the skill root on 2026-11-20.

| Command | Environment | Result |
| --- | --- | --- |
| `python3 tests/test_evaluate_assignments.py` | system Python 3.12, pandas 3.1, pyarrow 26 | pass |
| `/home/ebaird/miniconda3/envs/sainsc/bin/python tests/test_check_platform_inputs.py` | sainsc env, tifffile 2026.10.15 | pass |

`test_evaluate_assignments.py` covers a perfect assignment, a merged method cell,
a split reference cell, unmatched transcripts, duplicate transcript IDs, and a
cell table without `transcript_counts`. `test_check_platform_inputs.py` covers a
minimal Xenium-like directory and the missing-input report. The tests use
temporary files only; they do not read research objects or use the network.

The check script needs `tifffile` for the DAPI audit; run it in an environment
that has it. The evaluate script needs pandas and pyarrow.

## Structural check

`python3 /home/ebaird/.config/opencode/skills/bioinformatics-skill-authoring/scripts/check_skill.py .`
reported PASS on 2026-11-20: 1,503 words, 12 sections, 9 completion criteria,
5 reference pointers, 0 errors, 0 warnings.

Installed with `./sync_skills.py install`; both `~/.agents/skills` and
`~/.config/opencode/skills` report `linked`, and the checker passes from the
installed path. Initial release commit `a3712c3` in `/home/ebaird/skills`.

## Activation prompts

Should trigger:

1. "My Xenium Cellpose run found 5,000 cells. Was it configured correctly?"
2. "Generate a cell × gene matrix from these transcripts and add it to the
   Xenium Explorer bundle."
3. "Should I use Proseg or BIDCell for this spatial section, and how do I know
   the matrix is usable?"

Should not trigger (near-misses):

1. "Cluster my Seurat object and find marker genes." → **seurat-qc-clustering**
2. "Test differential expression between tumour and control." →
   **single-cell-differential-expression**
3. "Integrate two spatial samples and compare clusters." → integration /
   **reference-cluster-representation**

## Real-data evidence

The Dec25 Xenium benchmark supplied the observed failure modes and the reference
numbers. The evaluation ran in persistent session `spatial-dec25-segeval-py2`
(Slurm job 46671; the earlier session was 46669). The full-resolution Cellpose
run was on the GPU host `ws-gcm-lab`, RTX 4500 Ada.

| Method | Cells | ROI capture | Reference-assigned capture | Median purity | Median recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cellpose cpsam, full-res tiled | 151,251 | 41.3% | 56.1% | 0.947 | 0.945 |
| Cellpose cpsam, 0.5 µm, cellprob -1.0 | 99,697 | 37.2% | 50.5% | 0.918 | 0.941 |
| Proseg | 130,980 | 73.6% | 99.9% | 0.568 | 0.617 |
| Segger, nearest-centroid dedup | 163,591 | 64.1% | 87.0% | 0.769 | 0.766 |

Marker coherence (standardized 421-gene matrices): full-res Cellpose median max
cosine 0.563 (90.5% above the null), Proseg 0.485 (83.3%), Segger 0.563 (92.3%),
BIDCell pilot 0.653 (97.1%). The earlier 86.5% / 78.6% "capture" values were
`method_assigned_tx / reference_assigned`, i.e. assignment volume, not matched
capture; they are retained here only as a correction record.

BIDCell was observed to fail on configuration. Its whole-image OOM is fixed by
forcing patches, and a 3,061-cell stratified reference plus `ct_idx`/`cell_type`
metadata allowed preannotation and training. Full-ROI prediction at 0.5 µm/px was
interrupted by host reboots after 184 of 112,158 patches; it is not viable at that
scale on a 60 GB host. A 1 mm² pilot then completed: 5,450 cells, 44.4% capture,
median purity/recall 0.891/0.991, marker coherence 0.653 (97.1% above the null).
That is a pilot-region result, not a full-ROI matrix. ComSeg's smaller-tile pilot
(1 mm², 250 µm, 20 GB, 1800 s) timed out on 2 of 16 tiles and produced one tile
result before the 2 h Slurm limit (job 46677); it is not viable at this density.
Treat both as observed failure plus a proposed fix, not as validated success.

## Explorer polygon packaging (2026-11-30)

The full-resolution Cellpose deliverable was checked against the mask: 151,251
retained mask cells, 149,184 with at least one assigned transcript, 2,067 removed
from the Explorer geojson. The corrected geojson had 149,184 features and md5
`67bbb2473a6e6daf730385921e68901e`; the unfiltered 151,251-feature file was
603,391,111 bytes. The filtered file was used for the Xenium Ranger import on
node1 (Slurm job 47537); the import completed successfully with 149,184 cells and
`outs/experiment.xenium`. This validates the packaging check on real data; it
does not establish that Xenium Ranger rejects the unfiltered file, because the
earlier attempt failed during mask allocation before cell validation.

## Explorer bundle consolidation (2026-12-01)

The Cellpose full-res and core-only Segger standalone imports were consolidated
into `benchmark_bundle/cellpose_fullres/` and `benchmark_bundle/segger_clean/`,
with root pointers `experiment_cellpose_fullres.xenium` and
`experiment_segger_clean.xenium`. Every referenced morphology, transcript and
method-zarr path existed after deletion of the 27 GB and 25 GB standalone copies;
the shared bundle is 35 GB. This validates the packaging rule on real data; the
consolidated pointers were not opened in Xenium Explorer here.

## Cell polygon shape (2026-12-01)

Convex-hull polygons built from assigned transcripts are not improved by alpha
shapes: on the clean Seeger result the alpha shape kept 95-99% of the hull area at
3-8 um cutoffs, because in-cell transcript spacing is about 1 um. Shape audits
should therefore test the assignment, not the polygon rule, and comparing the same
window against an image-based method exposes overlap and cross-nucleus edges that a
per-cell elongation summary does not.

## What the validation does not establish

The tests establish that the helper computes the documented metrics and rejects
duplicate IDs. They do not establish that a segmentation is biologically correct,
that a marker profile is specific, or that a matrix is suitable for a particular
downstream model. The real-data numbers are descriptive against a Xenium default,
which is not ground truth and is nucleus-derived. CosMx and MERSCOPE branches are
unvalidated.

## Storage-waste prevention revision — 2026-12-18

Documentation-only change: added the storage save/checkpoint gate pointing to
**storage-reconciliation**, so full object copies are not retained per stage,
model or candidate policy. Official structural checker passed; existing
functional tests were not rerun for this prose-only revision. This does not
establish independent-agent behavior or change scientific decisions.
