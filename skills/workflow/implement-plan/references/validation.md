# Development validation

## 2026-11-23

### Scope

Prose workflow. No research object was loaded or written: a file-only authoring
task, exempt from the persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/implement-plan
PASS implement-plan: 827 words, 8 sections, 7 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "run the approved May plan"; "resume the
integration from the checkpoint"; "execute the plan on the persistent worker".
Near-misses: "decide the resolution for me"; "write the Results section"; "why is
the DE sign inverted" (that is `scientific-debugging`). The near-misses name a
method choice, reporting and diagnosis, which the description excludes.

### Real-data dry run

Audited `SCRNAseq/analysis/SCENTINELmay26-reanalysis/integration/logs`, which
already holds `*_run.json` records. Their shared keys are `question`, `approved`,
`baseline_commit`, `command`, `slurm_job_id`, `seed`, `parameters`,
`environment` and `uncommitted_source`. The stage log
`anchor_integration_run.log` prints its parameters (`k.anchor=5`, per-sample
counts) but carries no commit, seed or session header.

Two consequences, both folded in before release: the run-record table gained
`question`, `approval` and `status`, and the skill now says to extend an existing
`*_run.json` schema rather than invent a second one.

### Limits

The audit shows the record schema exists and where a stage log falls short. It
does not show the skill works end to end: no plan has yet been executed through
it, so the ordering, the checkpoint rules and the deviation stop are unvalidated
in use.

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

The gate now reads blocked entries from `logs/decisions.md`, and the Methods
summary is drawn from the chosen entries rather than from a table in the plan.
