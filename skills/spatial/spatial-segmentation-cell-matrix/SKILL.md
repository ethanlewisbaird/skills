---
name: spatial-segmentation-cell-matrix
license: MIT
description: Build a validated cell or spot × gene matrix from imaging spatial transcriptomics. Audit platform inputs and pixel scale, choose a segmentation or segmentation-free method, convert assignments to platform boundaries and counts, evaluate capture, boundary agreement and marker coherence, and add to a Xenium Explorer bundle without duplicating shared inputs. Use when generating a cell-gene matrix from Xenium, CosMx or MERSCOPE data or deciding whether a segmentation run was configured correctly; downstream QC, clustering and differential expression are separate workflows.
---

# Spatial segmentation and cell-gene matrices

The product is a count matrix whose rows are cells, spots or regions and whose columns are panel genes, plus the evidence that the assignment behind it is usable. A matrix built from a mis-scaled image, a broken tile job or a table with the wrong cell IDs is confidently wrong. The method, the target (nucleus, whole cell, spot or region), the image scale, the parameters and the validation design are Ethan's decisions; this skill produces the evidence and the matrix only after those decisions are recorded.

## Establish the platform contract

Inventory the run before writing any matrix: platform, transcript table, panel, image, pixel size, coordinate frame and the platform's own assignment. The default is the baseline, not truth, and it is often the only complete assignment after a bundle is overwritten.

For Xenium, verify `transcripts.parquet` (rows, features, `is_gene`, QV), `morphology_focus/ch0000_dapi.ome.tif` (shape, `PhysicalSize`, JPEG2000 decode), `subset_offsets.json` and the default cell/nucleus boundaries. Recover the original `cell_id` from the raw transcript table when a shared bundle table carries a method's IDs. CosMx and MERSCOPE contracts are unvalidated; treat them as hypotheses.

Use a verified persistent interpreter for stages that load transcripts or write derived results; file-only audits may run separately.

Completion: an input audit table with platform, image µm/px and shape, panel count, transcript count, coordinate frame, default-assignment path and the decoded image check. Run `scripts/check_platform_inputs.py`; read `references/platform_inputs.md`.

## Fix the reference and target

State what a row represents: nucleus, expanded cell, spot or segmentation-free region. A whole-cell method compared with a nucleus-derived default shows low boundary agreement by construction; that is not evidence of a worse method. Name the capture denominator as ROI gene QV-passing transcripts, not the full experiment, and state the ROI area used for density.

Choose the comparison set: platform default over the same ROI, a manually reviewed region, or a reference-label check. Keep the target constant across methods. If no whole-cell reference exists, report boundary agreement as descriptive and use marker coherence as the separate biological check. `references/evaluation.md` gives the formulas and the reference-partition limits.

Completion: a design row naming the target, reference assignment, denominator, ROI area and comparison set, with the same target for every method.

## Prepare the image at the model's scale

Convert pixel size to object size before choosing a model. Cellpose-SAM is trained on roughly 7.5–120 px objects (mean 30); a 4–6 µm nucleus is 4–6 px at 1 µm/px, 8–12 px at 0.5 µm/px and 19–28 px at 0.2125 µm/px. Small objects at the wrong scale are missed, not merely blurred.

Do not upsample a coarse image to manufacture detail; regenerate from full resolution. If a model resizes the whole image because `diameter` differs from its training mean, tile and stitch the cores; whole-image upsampling at 1.4 GP is an avoidable OOM. For BIDCell, set `nuclei.max_height`/`max_width` below the image dimensions to force patches.

Xenium DAPI is JPEG2000: install `imagecodecs` and reload `tifffile.tifffile` (the implementation module), not just the package, in a long-running interpreter.

Completion: an image with stated µm/px, object size in pixels, tile/patch plan and a successful full-image decode.

## Choose a method under a decision request

Do not select a method, target or parameters inside the skill. Present candidates and evidence. `references/method_notes.md` carries the per-method inputs, parameters, observed failures and current status, including segmentation-free `points2regions`/SSAM. A segmentation-free method is a valid branch, not a failed segmentation; its rows are regions, not cells, and it is not scored on cell purity.

Completion: a named method, target and parameter set with the decision that authorized it and a note on what would falsify the choice.

## Run and preserve the assignment

Keep the transcript→cell table, not only the mask or polygons. Without it the method cannot be scored on capture or boundary agreement, and the bundle cannot be repaired. Record the exact command, environment, versions and scheduler job. For tile-based methods, expose per-tile RSS and wall-clock caps; a run that kills most tiles still writes a plausible but tiny result.

Check unique `transcript_id`, assigned fraction against the ROI denominator, transcripts per cell, cell count and area. A mask can contain many one- or two-pixel labels that contour extraction drops; report mask labels and retained cells. Degenerate polygons (median area near 1 µm²) indicate a broken conversion even when the assignment is intact. `references/provenance_and_pitfalls.md` lists the observed failures.

Completion: a transcript_id→cell_id table with a unique-key check, a mask or boundary file, and a row-count reconciliation to the input.

## Convert to boundaries, counts and the Explorer bundle

Convert to the platform import format and build counts from the same assignment. Build the polygon file from cells with at least one assigned transcript, not from every mask label, and keep the mask label count and the polygon feature count as separate numbers. Record the feature count and the file md5; a polygon file rebuilt from the mask can silently reintroduce labels that no transcript supports. For Xenium, `xeniumranger import-segmentation` accepts transcript assignments and viz polygons; keep the `experiment_<method>.xenium` pointer. Build the cell × gene matrix from assigned transcripts, not a stale bundle table, and write native import files plus an AnnData/CellxGene-ready matrix with spatial coordinates.

Add the method to an existing Xenium Explorer bundle; do not duplicate shared inputs. The bundle owns one `transcripts.zarr.zip`, `morphology_focus/`, `aux_outputs/` and `gene_panel.json`; a method contributes only its cell/feature zarr and analysis files plus a root pointer. `xeniumranger import-segmentation` writes a standalone `outs` that copies the shared payload; move the method files into the shared bundle, rewrite the pointer, verify every referenced path, then delete the standalone copy. After the evaluation table is recorded, keep full assignment/bundle outputs only for accepted or explicitly comparative methods; archive unused method outputs and method-specific inputs through **storage-reconciliation**, never leaving one full copy per candidate method.

Completion: import files, a counts matrix whose IDs match the assignment, an experiment pointer plus method directory with no duplicated payload, and no unused method copies left local.

## Evaluate the matrix

Use one reference and denominator for every method. Report capture (matched ROI QV-passing gene transcripts / denominator), cell or region count, density on the stated ROI area, weighted and median purity/recall, split/merge fractions and marker coherence. Weighted and median answer different questions; report both when the distribution is skewed.

Boundary agreement is descriptive: purity is the fraction of a method cell's matched transcripts in its majority reference cell; recall is the fraction of a reference cell's transcripts in its majority method cell. A nucleus method can have high median purity and low capture; a whole-cell method high capture and low purity against a nuclear default. Neither is accuracy.

Marker coherence needs a null: permute gene labels within rows, pool the maximum cosine and report the 95th percentile, confident fraction and best-vs-second margin. A high confident fraction with a tiny margin means the panel does not separate labels, not that the segmentation is correct. Use `scripts/evaluate_assignments.py`; `references/evaluation.md` gives the formulas.

Completion: one row per method with capture, count, density, purity/recall (or the segmentation-free alternative), marker coherence, null threshold and the target caveat.

## Record and hand over

Write one run record per matrix: platform and input versions, image and panel, method and target, exact parameters, environment, persistent session and Slurm job, reference and denominator, evaluation table, the decision and its rationale, and the matrix path. Do not create separate handoff documents. Hand the matrix to **seurat-qc-clustering**; differential expression is **single-cell-differential-expression**, and label representation is **reference-cluster-representation**.

Completion: the run record and matrix path are written, the evaluation table is linked, and the downstream skill is named.

## Hard gates

- No method, target, scale or parameter is chosen inside the skill. Present evidence and wait for Ethan.
- No matrix is written without a verified transcript→cell assignment and a matching row count.
- No method comparison mixes targets or denominators. A whole-cell method and a nuclear reference are not the same task.
- No bundle or shared transcript table is trusted until its cell-ID provenance is checked against the raw platform table.
- No standalone per-method Explorer `outs` is left as the final state; the shared payload exists once and the method is a directory plus pointer.
- Any stage that loads transcripts or writes derived results runs in a verified persistent interpreter; a dead worker is not permission for a one-shot fallback.

## Decision request

1. Method and target: segmentation (nucleus, whole cell) or segmentation-free (spot, region), and which candidate.
2. Image scale: full resolution, 0.5 µm/px or 1 µm/px, with the object size in pixels.
3. Parameters: tile/patch size, diameter, thresholds, RSS and wall-clock caps.
4. Reference and markers: platform default, scRNA reference, combined normal + tumour reference, and the marker rule.
5. Validation design: reference partition, denominator, ROI area, null, and whether a manual region is required.
6. Bundle inclusion: add to the existing Xenium Explorer bundle, and confirm no shared input is duplicated.
7. Which methods' full outputs are retained locally after evaluation; archive the rest via **storage-reconciliation**.

## Validation

Run the synthetic tests from the skill root: `tests/test_evaluate_assignments.py` covers perfect, merged, split, unmatched and duplicate assignments plus a cells table; `tests/test_check_platform_inputs.py` covers a minimal Xenium directory and missing inputs. The check script needs `tifffile`; the evaluate script needs pandas and pyarrow. Record the date, commands, versions and pass/fail in `references/validation.md`, together with the real-data evidence and limits. Test activation against three trigger prompts and three near-misses.

Completion: the tests pass from a clean shell and the validation record is dated.

## Limits

Xenium is the validated platform; CosMx and MERSCOPE contracts are unvalidated. Segmentation-free regions are not cells and cannot be scored as cells. The platform default is a baseline, not ground truth, and a nucleus-derived default cannot validate a whole-cell boundary. Marker coherence is descriptive and depends on panel separability. Human-trained models applied to another species need an explicit out-of-domain justification. No matrix in this skill establishes a biological conclusion; that belongs to the downstream analysis.
