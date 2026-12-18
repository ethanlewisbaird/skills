# Development validation

## 2026-11-23

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/pilot-probe
PASS pilot-probe: 644 words, 8 sections, 7 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "try it on two samples and see if the structure
survives"; "make a quick version of this figure so we can argue about it";
"before committing, does this covariate regression eat the signal". Near-misses:
"run the approved plan"; "decide the resolution"; "write the figure for the
paper". The near-misses name execution, decision and reporting, which the
description excludes.

### Real-data check

`SCRNAseq/analysis/SCENTINELmay26-reanalysis/subset_reanalysis/` is the existing
pattern the skill points at: `code/`, `figs/`, `objects/`, `tables/` and a
`README.md`, kept beside the main analysis rather than inside it.

The audit also exposed a difference. That directory is a *retained* analysis, not
a probe: its artefacts stayed, and nothing marks it as disposable. The skill's
deletion rule is therefore not demonstrated by prior work, and the naming rule
(`probe_<question>_<date>`) is new.

### Limits

No probe was built. The claim that subsetting answers a method question cheaply is
unvalidated here, and the retention rule has no precedent in this repository, so
it depends on the decision entry being written first.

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

The verdict is written into the decision entry, and the probe script is pointed
at from there.

## Storage-waste prevention revision — 2026-12-18

Documentation-only change: added the storage save/checkpoint gate pointing to
**storage-reconciliation**, so full object copies are not retained per stage,
model or candidate policy. Official structural checker passed; existing
functional tests were not rerun for this prose-only revision. This does not
establish independent-agent behavior or change scientific decisions.
