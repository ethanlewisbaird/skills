# Development validation

## 2026-11-23

### Provenance

Upstream `research` is 138 words and assumes a repo with a notes convention. This
fork keeps its structure (delegate, primary sources, one Markdown file) and adds
the source ranking, the note location and the provenance fields this work needs.

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/research
PASS research: 518 words, 6 sections, 5 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "what does CellBender's rho actually estimate";
"did Harmony's default change between these versions"; "check what the method
paper assumes about replicates". Near-misses: "run the analysis"; "which
normalisation should we use" (that is a decision); "summarise this paper for the
report". The near-misses name execution, method choice and reporting, which the
description excludes.

### Real-data check

The primary-source ranking was tested against the project's own record rather than
a live delegation. `SCENTINELmay26-reanalysis/analysis.md` cites behaviour by
version (Cell Ranger 9.0.1, CHOIR 0.3.0, Seurat SCT v1 with stated argument
values), which is the form the note must produce: a claim tied to a version, not
"the documentation says".

### Limits

No delegation was run, so the note's usefulness to a real decision is untested,
as is whether a background agent reliably reaches the installed source rather than
a tutorial. The ranking is a policy, not a measurement.
