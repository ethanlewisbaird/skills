# Development validation

## 2026-12-17 — completed run used as the source

The skill was extracted from the regional 3D landscape run recorded at
`5kb_scglue/binlinks/merged01/bivalency/epigenetic_landscape_kv_enhancers/logs/2026-12-17_region_3D_summary_2L_8822257_8822506.md`
under the nanoCT project root. The completed run filtered the merged01 chromatin object to labels `0`–`14` (16,075 of 16,079 cells), counted 91 H3K27ac fragments in 89 cells and 60 H3K27me3 fragments in 56 cells over `2L:8822257-8822506`, and produced a four-trace HTML with a 350x350 surface per panel (RNA shown as not available for the non-gene interval). Its known-answer validation recomputed `ENH:nvy1` (`2R:24275290-24275807`) and matched the archived `nvy1_3D_summary.html` with maximum absolute differences of `8.18e-10` (H3K27ac), `7.96e-10` (H3K27me3) and `2.41e-4` (EP; mean `8.13e-8`). The run used persistent session `nanoct-region-landscape-py2`, Slurm job `52017`, and output Git commit `c6fceefbc05cd90acdb43604ad8e58d30bd43e97`.

This real-data check validates the approved method implementation for the existing reference inputs. It does not validate the optional RNA panel, which the source regional run did not compute, or any biological interpretation.

## 2026-12-18 — synthetic helper validation

Command (run from this skill directory):

```bash
/usr/bin/python3 tests/test_landscape_3d.py
```

Environment: Python 3.10.12, NumPy 1.24.2, SciPy 1.10.1, Plotly 5.13.0, pysam 0.20.0. The helper suite is a file-only, synthetic utility: it loads no research object, uses no network and needs no Slurm allocation. All 21 tests passed.

The suite covers these failure modes and contracts:

- Direct-region syntax, optional `chr` normalisation, 0-based half-open intervals, negative/empty/non-integer coordinates and reversed intervals.
- CSV required columns, optional `rna_gene`, unknown-column rejection, duplicate-name rejection, output-name collisions and empty/invalid rows.
- Synthetic bgzip/tabix fragment counting with `chr` prefix input, a valid zero-fragment interval, a missing chromosome that must raise rather than return zero, header skipping and malformed-line rejection.
- Barcode alignment: overlap report, zero-overlap rejection and duplicate-cell rejection.
- EP sign and zero behaviour, input-shape/negative-count rejection.
- Cluster-mean EP shrinkage: zero-count shrinkage, finite weight arithmetic, input-order invariance and rejection of an all-NaN cluster.
- kNN inverse-distance weights and RNA transfer values.
- RNA log-normalisation and case-insensitive unique gene resolution, including missing and ambiguous genes.
- Synthetic surface placement: a high-valued cluster recovers its location, a second occupied region stays covered, uncovered corners are masked, and all-NaN input yields an empty surface.
- Palette orientation: H3K27ac high red, H3K27me3 high blue, EP `RdYlBu_r` red at high ac and blue at low ac, RNA green; fixed EP limits and 95th-percentile coverage limits.
- Plotly HTML round-trip with 3 versus 4 surfaces, expected colours and no placeholder surface for a missing optional RNA panel.

Known limits:

- The synthetic tests validate software behaviour only; they do not establish biological validity, enhancer activity, regulatory causality or lineage direction.
- The optional RNA panel was validated on synthetic counts and synthetic surfaces, not against an existing archived RNA landscape HTML.
- The helper tests do not exercise HDF5 object reading, tabix fragment files larger than the tiny fixture, persistent-worker staging, or the exact browser rendering of the exported HTML. Those remain operational checks performed in the project run and recorded there.
- The approved settings were validated for the reference merged01 inputs; replacement objects, changed labels or changed settings require a new decision and their own run validation.

Activation cold-read (2026-12-18): the description was read before opening the body. Prompts that should trigger it: "Draw a 3D epigenetic landscape for 2L:8822257-8822506 with high H3K27ac in red"; "Render ac, me3 and EP 3D landscape HTML for each region in regions.csv, with RNA expression from the rna_gene column"; "Make a 3D nanoCT epigenetic landscape summary for this enhancer region." Prompts that should not trigger it: "Make a 2D scatter epigenetic landscape for SoxN"; "Run differential H3K27ac analysis between clusters"; "Make a TSS marker heatmap for chromatin versus RNA." These were manual description checks, not agent-runtime activation tests.
