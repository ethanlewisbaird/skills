# Development validation

## Historical report and evidence gap

The README reported synthetic R checks on 2026-11-05 in Slurm job 40501, using R
4.4.2, ggplot2 4.0.2, scales 1.4.0 and colorRamps 2.3.4. The corresponding test
file and a local validation record were not bundled with the skill, so that run
could not be reconstructed from the repository alone. The 2026-12-15 fixture
below is the reproducible baseline; it does not certify the unavailable
historical test implementation.

## 2026-12-15 — reproducible mechanical checks

Scope: style/infrastructure validation on synthetic data frames only. No
biological research object was loaded and no network was used. The
persistent-analysis and Slurm requirements therefore do not apply.

Command, run from the skill root:

```bash
/data/ebaird/miniconda3/envs/R_process7/bin/Rscript --vanilla \
  tests/test_single_cell_plot_style.R
```

Environment: R 4.4.2, ggplot2 4.0.2, scales 1.4.0, colorRamps 2.3.4 and jpeg.
All seven fixture groups passed:

1. `feature_palette_endpoints`: 21 colours with the documented deeppink tail and
   no duplicated colour strings.
2. `shared_limits_and_negative_scores`: a value of -0.5 has the same mapped
   colour in two panels whose second values differ, and no score becomes `NA`.
3. `explicit_palette_override`: black-to-white replaces, rather than appends to,
   the default palette.
4. `dotplot_endpoint_saturation`: values below 0 and above 2.5 are squished to
   the endpoints rather than discarded.
5. `categorical_palette_overflow`: the default and high-contrast palettes have
   their documented lengths and a request beyond the palette errors instead of
   recycling.
6. `cluster_order_legend_and_input_checks`: clusters 1, 2 and 10 stay in numeric
   order, the cluster legend is absent, and missing coordinate columns error.
7. `jpeg_export_300dpi`: a 4 × 3 inch JPEG is 1200 × 900 pixels and non-empty.

A red control copied the skill to a temporary directory and changed only the
feature scale to ignore its supplied `limits`. The suite exited 1, as required;
the source skill was unchanged. This demonstrates that the shared-limit check
can fail on the defect it is meant to catch.

Structural check:

```text
PASS single-cell-plot-style: 1629 words, 7 sections, 0 completion criteria,
1 reference pointer, 0 errors, 1 warning
```

The remaining warning is the absence of per-step `Completion:` lines in this
style skill; it is accepted rather than counted as clean validation.
`./sync_skills.py install` and `./sync_skills.py check` report `linked` in both
discovery roots, and the installed validation record was re-read.

## Activation cold read

The unchanged description fits these triggers: "make single-cell feature plots
in our default style"; "share feature colour limits across genotype panels";
"label clusters on a UMAP and remove the cluster legend". Near-misses are
"choose an enrichment-dotplot colour scale" (explicitly excluded), "choose the
differential-expression model" (the DE workflow), and "select QC cutoffs and
cluster resolution" (the QC/clustering workflow).

## Real-data visual evidence

During the 2026-12-11 marker-grid session, Ethan successively chose feature-plot
point sizes 0.3 and then 0.1 after inspecting a 43,777-cell UMAP. At 0.1, cell
boundaries and local expression gradients were more visible at 300 dpi. The same
session recorded `max.cutoff = "q99"` for MAGIC-imputed expression. These are
human visual and reporting decisions, not assertions tested by the synthetic
fixtures. The fixtures do not test Seurat's `FeaturePlot` or `DimPlot` wrappers,
MAGIC imputation, or biological interpretation.

## What this validation does not establish

The tests establish mechanical helper behaviour and export dimensions. They do
not establish that 0.1 points are optimal for other datasets or output sizes,
that q99 clipping is appropriate for another assay, that a colour scale is
perceptually optimal, or that any plotted biological pattern is correct.
