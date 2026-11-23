# Development validation

## 2026-11-23

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/wayfinder
PASS wayfinder: 1146 words, 10 sections, 9 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "this integration has too many open decisions for
one session"; "map out the whole reanalysis before we start"; "what is the next
decision on the atlas effort". Near-misses: "write the plan for this one
question" (`to-analysis-plan`); "run the next stage" (`implement-plan`); "write
the report". The near-misses name a single settled question, execution and
reporting, which the description excludes.

### Real-data dry run

Audited `SCRNAseq/analysis/2024gal_2026_int`, which holds 20 top-level
sub-question directories (augur, diffusion_pseudotime, iclip_reclustering and
variants, imp_syp_targets, …). That is the shape the skill targets: several
questions sharing a destination, too many to hold in one session.

- A destination can be stated from the project README, and the fog written from
  the directory list without opening any result.
- Twenty sibling directories also show the risk the skill is meant to reduce: the
  frontier is invisible without a map, and "which of these is settled" cannot be
  answered from the layout.
- The cross-project map root (`SCRNAseq/analysis/wayfinder/`) does not exist yet.
  It is created on first use; the skill states that rather than assuming it.

### Limits

The dry run confirms the effort shape and that the map's sections can be
populated from what a project already records. No live map has been charted, so
ticket sizing, the one-decision-per-session rule and the fog/ticket boundary are
unvalidated in use.
