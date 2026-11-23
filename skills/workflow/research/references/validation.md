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

## 2026-11-23 — revision: one decision record

A retro on the set found the same rule restated in five skills, with three
answers: decisions into `analysis.md`, into `logs/` "or `analysis.md` when it
exists", and into the plan's table. `analysis.md` cannot hold them, because the
report checker requires non-empty Results.

The rule now has one home, the project-record table in **grill-analysis**:
decisions go to the question's `logs/decisions.md`, append-only, one entry per
decision with status, class, chosen value, rejected options and what it blocks.
The plan references the record and its approval fixes which entries count; every
other skill appends to or links from an entry. The plan's Decisions table was
removed from `assets/plan_template.md` so the two cannot drift.

Re-run after the change: `check_skill.py` passes with no errors; word counts are
recorded in the README. Still unvalidated: no decision has yet been written,
superseded or read by a later skill, so the entry format and the append-only rule
are untested in use.

The note is linked from a decision entry in `logs/decisions.md` rather than from
a plan table, so the link survives the plan being frozen.
