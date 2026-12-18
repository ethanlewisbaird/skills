# Agent guidance

For R/Seurat or Python analysis on Slurm, use $persistent-analysis to check for and reuse a suitable loaded session before starting another interpreter or allocation.
If no suitable session exists, follow the skill’s persistent setup/clarification path; do not silently fall back to one-shot large-object Rscript/Python jobs for plotting or iterative analysis.

Before saving a multi-GB object or checkpoint, or reconciling/archiving/deleting bulk data or moving the data root, use $storage-reconciliation.
