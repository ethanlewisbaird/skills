---
name: nanoct-epigenetic-landscape
license: MIT
description: Render interactive 3D epigenetic landscape HTML for genomic regions on a nanoCT RNA UMAP. Accept a direct chrom:start-end region or a CSV of regions, count H3K27ac and H3K27me3 fragments, compute EP, transfer chromatin values to RNA cells, smooth a 350x350 surface and optionally add matched gene RNA expression. Use for 3D ac/me3/EP region summaries or multi-region regional HTML; 2D scatter, sheet and gene-card landscapes, heatmaps, differential tests and integration are separate workflows.
---

# nanoCT epigenetic landscape (3D)

Produce interactive 3D HTML landscapes for genomic regions on the fixed nanoCT RNA UMAP. Each region has H3K27ac, H3K27me3 and EP panels (epigenetic potential: log1p H3K27ac CPM minus log1p H3K27me3 CPM), plus an optional RNA-expression panel when a matched gene is supplied. The plots are descriptive: they show chromatin signal transferred onto a transcriptomic embedding and do not establish regulatory causality or lineage direction.

Approved settings from the 2026-12-17 validated run are fixed for this skill version: kNN k=5 in `X_glue` with inverse-distance weights, raw-count transfer for the H3K27ac and H3K27me3 panels, EP shrinkage toward the RNA-cluster mean with k=3, 350x350 grid with Gaussian `sigma=2.2` and coverage threshold 0.15, chromatin labels `0`–`14`, H3K27ac high in red, H3K27me3 high in blue, EP `RdYlBu_r`, and RNA `log1p(counts / nCount_RNA * 1e4)`. The accepted input paths, formulas and worker recipe are in [methods](references/methods.md).

## Scope the region request

Accept either one direct region as `chrom:start-end` or a CSV with columns `name,chrom,start,end` and optional `rna_gene`. Coordinates are 0-based half-open, matching the fragment index. One CSV row produces one HTML. A direct region produces three panels; the RNA panel is added only when `rna_gene` is supplied. Reject non-integer or negative coordinates, `end <= start`, duplicate names, unknown CSV columns and empty CSVs before touching objects.

Use `parse_region_spec` or `read_regions_csv` in `scripts/landscape_3d.py`. Direct regions normalise an optional `chr` prefix; CSV names must be unique and should not collide after filename sanitisation.

Completion: a validated region table with `name`, normalised `chrom`, `start`, `end`, optional `rna_gene`, source file and one output path per row; invalid input rejected before object work.

## Hard gate: verified persistent worker

Every stage that loads the RNA or chromatin object, builds the kNN mapping, counts fragments or renders HTML runs inside a verified **persistent-analysis** worker. Check for a suitable existing session first and record its session name and Slurm job ID before loading objects; if none is suitable, follow the **persistent-analysis** setup/recovery path. A one-shot `python`/`Rscript` object-loading fallback is not allowed.

The compute node must see every input path. If `/data` is not mounted on that node, stage the required objects and fragment files to a node-visible directory, record the staging path, and copy the HTML and manifest back to the intended output directory. Reading the legacy chromatin object with `anndata` may fail on `uns/__scglue__` metadata; read the required arrays inside the persistent worker with `h5py` instead of rewriting the accepted object or substituting a one-shot process.

Completion: run record naming the persistent session, Slurm job ID, verified input paths and any staging directory before the first object is loaded.

## Verify inputs and signal alignment

Use the validated reference inputs listed in [methods](references/methods.md), or approved replacements recorded with the run. Verify object shapes, cell identifiers, `X_glue` order and `X_umap` order before computing any region. Keep chromatin cells whose `rna_label_transfer` label is one of labels `0`–`14`; report the retained and excluded counts.

Check fragment barcodes against the chromatin cell barcodes with `barcode_overlap`; zero overlap is a hard error and the overlap fraction is recorded. Count genome-wide fragment totals with `fragment_totals` from both fragment files. A missing chromosome must raise an error, not return zeros; use `count_fragments`, which normalises an optional `chr` prefix and rejects chromosomes absent from the fragment index. A valid interval with no fragments legitimately returns zeros and is recorded as zero coverage.

When a CSV row has `rna_gene`, resolve it case-insensitively against the RNA object with `resolve_gene_name`; a missing or ambiguous gene is an error. When `rna_gene` is absent, omit the RNA panel rather than drawing a placeholder.

Completion: an input-check table with object shapes, retained label set, barcode overlap count and fraction, fragment total counts and resolved gene names; mismatches stop the run.

## Compute the approved surfaces

Follow the exact approved formulas in [methods](references/methods.md). For each region:

1. Count H3K27ac and H3K27me3 fragments over the interval for the retained chromatin barcodes with `count_fragments`.
2. Compute per-cell EP with `compute_ep` using genome-wide fragment totals, then shrink it toward the transferred RNA-cluster mean with `shrink_to_cluster_mean(..., k=3.0)` and the per-cell `ac + me3` fragment counts.
3. Transfer the H3K27ac counts, H3K27me3 counts and shrunk EP to RNA cells with `transfer_to_rna`, using kNN `k=5` fitted on chromatin `X_glue` and queried on RNA `X_glue` and `inverse_distance_weights`.
4. Build each 350x350 surface with `sheet_on_umap(..., grid=350, sigma=2.2, coverage_threshold=0.15)`.
5. When `rna_gene` is present, take that gene's RNA counts and the approved library size from the RNA object, apply `log_normalise_counts` with scale factor `1e4`, and grid that vector with the same `sheet_on_umap` settings.

Do not read old combined imputed layers as a substitute for region fragment counting; they use a different construction and can contain NaN for features without a TSS. Do not change the kNN k, label set, EP shrinkage, normalisation, grid or smoothing inside this skill.

Completion: for every region, a manifest row with fragment totals, retained-cell count, finite-pixel counts and finite min/max for each requested surface.

## Render the interactive HTML

Call `render_landscape_html` from `scripts/landscape_3d.py`. It produces one self-contained Plotly HTML with three required 3D scenes (`H3K27ac coverage`, `H3K27me3 coverage`, `H3K27ac - H3K27me3`) and an optional fourth scene `RNA expression (<gene>)`. Assign colours exactly as `PANEL_COLORSCALES` defines: H3K27ac high red (`Reds`), H3K27me3 high blue (`Blues`), EP `RdYlBu_r` with high ac red and low ac blue, RNA high green (`Greens`).

Colour limits are part of the approved display: fixed `-0.05` to `0.05` for EP, and `0` to the 95th percentile of finite surface values for H3K27ac, H3K27me3 and RNA. The shared limits and panel titles keep regions comparable; do not autoscale one panel from its own maximum. Missing RNA is represented by omitting the fourth scene, not by a placeholder panel. After writing, read the HTML back with `panel_trace_summary` and confirm 3 or 4 surface traces with finite pixels of the expected grid shape.

Completion: one readable HTML per region with 3 or 4 finite 3D surface panels, plus its saved trace summary; a failed read-back stops the run.

## Record outputs and provenance

Write `landscape_manifest.tsv` under the requested output directory (or `tables/` in the project layout) with one row per region. Include `name`, `chrom`, `start`, `end`, `rna_gene`, `html_path`, `n_chrom_cells`, `n_ac_fragments_total`, `n_me3_fragments_total`, `finite_pixels_ac`, `finite_pixels_me3`, `finite_pixels_ep`, optional `finite_pixels_rna`, finite min/max for each surface, `grid`, `sigma`, `knn_k`, `shrink_k`, `rna_scale_factor`, `ep_clip`, `coverage_clip_pct`, `worker_session`, `slurm_job`, input paths, Git commit and approval reference.

Write one run record under `logs/` naming the command, worker session and Slurm job, input object paths and versions, region CSV or direct region, approved settings, validation checks, output HTML paths, manifest path and any staging cleanup. Update the existing project README or analysis narrative; do not create a separate validation report or copy accepted objects. Clean task-created staging and temporary files after copying outputs back.

Completion: manifest and run record exist, every HTML is linked from the manifest, and output paths plus provenance are recorded.

## Limits

These surfaces are descriptive. kNN transfer mixes neighbouring transcriptomes, Gaussian smoothing spreads signal, and cluster shrinkage pulls cells with few fragments toward their cluster mean; a sparse interval is dominated by transfer and shrinkage rather than local measurements. EP is a log-CPM difference, not a probability, transcription rate or causal activity. RNA expression is an optional transcript-level companion, not a same-cell chromatin measurement. The plot cannot establish enhancer activity, regulatory causality, lineage direction or cell-state transitions; those claims need a separate design and validation. Colour-clipped regions remain comparable on the display scale but values beyond the limits are hidden.

## Decision request

These choices are not delegated to this skill. The approved values above are recorded for this version; changing any input or setting requires a new decision from Ethan before the affected run proceeds.

1. Use the validated RNA and chromatin objects, fragment files and chromatin label set `0`–`14`, or approve replacements.
2. Change the approved 3D method: raw-count ac/me3 transfer, kNN k=5, EP shrinkage k=3, grid 350, sigma 2.2, coverage 0.15, or RNA scale factor 1e4.
3. Change the display convention: high H3K27ac red, high H3K27me3 blue, EP `RdYlBu_r`, EP limits `-0.05`–`0.05`, or 95th-percentile panel limits.
4. Add an RNA panel for a region without `rna_gene`, change its gene matching, or replace RNA library-size normalisation with another expression definition.
5. Interpret the surfaces as regulatory causality, enhancer activity or lineage direction; those are separate analyses.

## Validation

Run `/usr/bin/python3 tests/test_landscape_3d.py` from the skill directory (the system Python has `pysam`; a PATH conda Python may not). It exercises region and CSV validation, `chr`-prefix and missing-chromosome fragment checks, zero-coverage intervals, barcode alignment, EP sign, shrinkage order invariance, kNN weights and transfer, synthetic surface peak recovery, colour scales and dark-red/high-ac orientation, 3-versus-4-panel HTML round-trips and rejection of empty placeholder panels. The record in [validation](references/validation.md) also cites the real-data known-answer reproduction from the 2026-12-17 completed run and states what the validation does not establish.

Completion: the synthetic test suite passes and the validation record names the command, environment, date, sources and limits.
