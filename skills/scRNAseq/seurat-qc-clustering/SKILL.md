---
name: seurat-qc-clustering
description: "Interactive Seurat QC and clustering on Slurm: import public expression matrices or Cell Ranger data, align arbitrary sample/cell metadata, preview dataset-specific QC, detect and revise doublets by capture, compare clustering settings, curate clusters, recluster a subset, and resume checkpoints in persistent R. Use for scRNA-seq QC, PCA/UMAP, cluster exploration and marker reporting; integration and condition-level inference are separate workflows."
---

# Seurat QC and clustering

Turn an identified dataset into a defensible, documented clustering through an
interactive analysis. Ethan chooses biological aims and dataset-specific policies;
the agent executes established choices and presents evidence for unresolved ones.
Use `bioinformatics-socratic-mentor` in Balanced mode unless disabled or changed.

## Establish state and inputs

1. Read project instructions, imports, existing narrative and relevant run records.
   Inspect Git status and preserve unrelated work. Do not reorganize existing results.
2. Use **persistent-analysis** to list workers and verify dataset, scope, environment,
   allocation and object provenance before using a loaded object. Reuse the matching
   interpreter and derived variables. An empty/stopped registry requires that skill's
   setup path, never a one-shot large-object analysis. No suitable worker does not
   itself authorize reloading unspecified data. Development tests on tiny synthetic
   fixtures may use short Slurm allocations.
3. Clarify only consequential missing facts: research aim, count/expression provenance,
   species and feature IDs, sample/cell mapping, physical captures, intended checkpoint
   and stage. Inspect the public dataset's methods before assuming matrix.txt contains
   counts. Integer-looking values alone do not prove provenance.
4. Read [input and output contracts](references/input_output_contract.md) when importing,
   adopting an existing object, or resuming. Source `scripts/qc_clustering.R` **once**
   in the selected persistent interpreter. It defines helpers without loading data,
   configuring parallelism, reading a checkpoint, or running analysis.
   If that worker holds an older helper version, inspect the available functions
   and source provenance, then source only the revised helper definitions once in
   the same interpreter and record their new hash. Keep loaded objects, packages,
   resource settings and the original analysis records intact.

Use a maintained project stage script for each substantive operation. The helpers
are building blocks, not an automatic run-all pipeline. For an unfamiliar API or
package version, inspect the installed help and current authoritative documentation.

## Interactive analysis

Read [scientific decisions and execution](references/scientific_decisions.md) for
the relevant stage, including concrete API examples and stage-specific checks.

- **Preview first.** Import/adopt, calculate appropriate QC metrics, and save one
  decision-focused distributions figure with any proposed boundaries plus a
  count/feature scatter, with no preset cutoffs (`qc_preview()` does this by
  default). Preserve a small before-QC metadata snapshot; `qc_apply()` saves
  `tables/qc_metrics_before.csv` when given `out_dir`. After cell QC and, separately,
  after doublet removal, save one paired before/after figure with common axes and
  explicit stage labels using `qc_plot_qc_comparison()`. Request extra plot families
  or a pass/fail UMAP only when a specific decision needs them. Discuss evidence by sample/capture and the
  analysis objective. MAD or fixed rules are candidates, not universal defaults.
  When cutoffs are proposed, call `qc_preview()` again. Inspect its JPEGs and
  retention table; iterate until the dataset-specific policy is settled. Apply the
  returned preview with `qc_apply()`, so plotted and applied boundaries match.
  Zero mitochondrial reads are not automatically a failure. Reuse earlier explicit
  decisions; only filtering that depends on unresolved cutoffs waits for clarification.
  For a full QC/clustering run with unfiltered embedding diagnostics, complete the
  unfiltered elbow/UMAP/key-gene review below before applying QC, so those plots
  can inform the cutoffs. A request limited to QC metadata inspection does not
  authorize this extra modeling. Ask for key genes early while continuing QC work.
- **Doublets by physical capture.** Verify `capture_id` (or an explicitly chosen
  equivalent) from experimental/library metadata. Distinguish it from sample,
  genotype, condition and biological replicate. Multiplexed biological samples can
  share a capture. Run `qc_doublets()` on documented original counts, generally after
  basic cell QC and before final normalization. Review scores and retention before
  `qc_remove_doublets()`. Check the called fraction against the documented
  expected-rate band. If it exceeds that band, or the scores show no separation,
  refit with an independent configuration (`clusters = TRUE`, a different `score`,
  or another caller) and remove only calls supported by both fits; keep
  method-specific calls as flagged metadata. A low or high call rate is not evidence
  that the calls are correct. Missing capture identity blocks this stage, not
  independent QC inspection. Do not invent capture IDs or bypass a detection failure.
  When the first pass needs revising, follow
  [consensus doublet revision](references/subset_and_doublet_revision.md#consensus-doublet-revision)
  to keep the baseline calls, agree a consensus rule and validate the retained set.
- **Project-specific modeling.** Choose SCT versus log processing and explicitly pin
  SCT flavor. Cell-cycle scoring and regression follow the scientific aim: retaining
  biological state versus reducing cycle heterogeneity for cell-type analysis.
  Preserve counts/scores and state the risk of removing correlated lineage biology.
  Ask about ribosomal, sex-associated and transposon features **before**
  normalization or SCT, class by class, and record for each whether it is retained,
  excluded only from modeling features, or removed from the model gene universe. Do
  not infer one class's policy from a bundled recommendation or a previous dataset. Modeling-feature exclusion preserves their RNA
  measurements; complete feature removal is a distinct, explicitly requested option.
- **Explore clustering.** Inspect a saved PCA elbow and bounded PC/resolution sweeps.
  Save and show an elbow for the unfiltered diagnostic model and the post-QC model.
  **Pause after the elbow** to obtain Ethan's PC range and UMAP settings unless he
  has already specified them or delegated selection. Ask for key genes as needed;
  do not carry fly genes into other projects. `qc_plot_qc_umap()` assembles ordered,
  q99-clipped QC/key-gene panels plus Phase/doublet categories and a cluster plot.
  Label unfiltered embeddings as normalized but unfiltered diagnostic models,
  distinct from the accepted post-QC model. Do not regress away cycle signal in
  an unfiltered diagnostic model merely because the final model uses regression.
  Use `qc_umap_sweep()` for a user-defined PC/UMAP-neighbor/min.dist grid, including
  key-gene views. Graph clustering and UMAP layout have separate parameters.
  Consider marker coherence, stability/assignment transitions and sample/capture
  representation; UMAP appearance alone does not justify a choice. Reuse graphs and
  embeddings for resolution comparisons. **Pause after the comparison** for Ethan's
  final PC/resolution/layout choice unless explicitly delegated. A prior setting is
  a provisional reference, not approval of a new result. Record the choice and seed.
- **Unexpected sample separation.** When separation changes after QC or relative to
  an earlier analysis, follow the [sample-separation diagnostic](references/scientific_decisions.md#unexpected-sample-separation).
  Separate cell-removal effects from model refitting and verify whether earlier
  coordinates were integrated before attributing the change to filtering, depth or
  biology. Neighbour mixing is diagnostic evidence, not a target for choosing a model.
- **Curate using evidence.** Removing/merging clusters or applying marker gates is
  dataset dependent. Bind decisions to the current `partition_id`, use named
  mappings, preserve prior labels, and document reasons. Never transfer a numeric
  cluster ID from another run. Regenerate affected markers and figures afterward.
- **Recluster a subset.** When the next question concerns one population, one
  genotype or one state, follow
  [subset reclustering](references/subset_and_doublet_revision.md#subset-reclustering):
  state what the subset was selected on, decide whether to reuse the parent
  normalization and embedding or refit, keep parent labels as metadata, and re-run
  the PC/resolution choice for the new graph. Subset cluster IDs never transfer to
  the parent, or from the parent.
- **Preserve requested marker styling.** When creating or revising marker plots,
  read [marker plotting](references/marker_plotting.md) for selection, display
  settings and interpretation. Reuse loaded marker results for replots.
- **Describe evidence honestly.** Cluster markers and cluster-pair comparisons are
  exploratory; same-data clustering and testing do not establish independent
  statistical evidence. Do not interpret nominal p-values as justification for a
  merge, deletion or cell-type claim. Condition inference requires a separate,
  replicate-aware analysis with preserved counts.

## Resources, artifacts and completion

- Respect the verified Slurm allocation. `qc_resources()` is an explicit configuration
  step: total workers times BLAS threads must fit allocated CPUs. Default to serial
  execution; do not change a user's live parallel plan silently. Ensure memory and
  future-export limits fit the allocation; do not copy the legacy 64 GB export limit.
- **Save every produced plot as high-quality `.jpeg`: at least 300 dpi, quality 100,
  white background, sufficient physical size for legible labels.** Use
  `qc_save_plot()`; avoid implicit graphics devices and unsaved diagnostic plots.
  Inspect generated JPEGs before presenting them. Follow an explicit user override
  when another format is requested. Paginate crowded plots as needed.
- Keep one question-level directory, selected figures in `figs/`, necessary tables
  in `tables/`, accepted/justified checkpoints in `objects/`, and maintained scripts
  in `code/`. Reuse its existing `analysis.html` and report generator; ask before
  creating an HTML when none exists. Do not generate a report for skill development.
- Keep only decision-relevant artifacts. Core tables are the applied QC decisions,
  one metrics snapshot per stage, retention summaries, doublet calls and run
  records; core figures are one preview and one comparison per stage plus the
  selected embedding/marker panels. Do not retain a separate plot family for every
  metric at every stage. Delete figures and tables from superseded candidate
  policies once the applied policy is recorded, after keeping the compact numerical
  result in the narrative. Retain a rejected experiment only as the summary the
  project standards require.
- Save/resume checkpoints only at explicit, useful stages. `qc_checkpoint()` writes a
  full Seurat RDS with provenance; `qc_resume()` loads only the identified checkpoint.
  Keep one accepted/current object and only checkpoints an explicit downstream stage
  needs. Before writing another full checkpoint, archive or replace the superseded one
  through **storage-reconciliation**; never retain every candidate-sweep object. Prefer
  the workflow's tables when they carry the result. Do not put `readRDS()` in repeatable
  plot scripts. Legacy RDS files can be read once in an initializer and explicitly
  adopted after validating metadata and assays.
- Keep one compact record and execution log per substantive run. `qc_run_record()`
  records commands, inputs, settings, seed, environment, source hashes/status and Slurm
  identity. Persistent queue task logs can supply execution output; record session,
  task ID and upstream state so later work can resume. Do not serialize large inputs
  into a configuration/record or automatically retain every sweep object.
- Update the existing scientific narrative with methods, evidence, decisions and
  limitations. `qc_report_update()` can update one marked section in an existing HTML;
  if a generator exists, modify it instead so rerendering retains the narrative.
  Identify accepted outputs in the existing project README. Commit checked source
  and documentation only, leaving large/generated outputs outside Git.

For skill development or evaluation, read [validation](references/validation.md)
for historical findings, test commands and limitations. It is not needed for routine
analysis.
