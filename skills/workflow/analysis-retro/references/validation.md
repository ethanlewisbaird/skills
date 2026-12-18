# Development validation

## 2026-11-23

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/analysis-retro
PASS analysis-retro: 723 words, 6 sections, 5 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "why did that session cost so much"; "an error got
through, harden the environment"; "do a retro on the integration run".
Near-misses: "write up the results"; "reanalyse the May subset"; "review the DE
model" (that is `statistical_reviewer` or `single-cell-differential-expression`).
The near-misses name reporting, new analysis and method review, which the
description excludes.

### Real-data dry run

Applied to the session that authored the workflow skills. Three findings, all
acted on:

1. A recorded decision (plan in `analysis.md`) conflicted with the report
   checker's non-empty-section contract. The record location moved to
   `logs/plan.md`, and the conflict was surfaced rather than resolved silently.
2. A fenced template inside SKILL.md inflated the section count, because headings
   are counted inside code blocks. The template moved to `assets/`.
3. `writing-for-agents` was installed unmanaged, so no version controlled it. It
   was vendored into the repository.

The first two are exactly the "record completeness" and "navigation" categories;
the third is "skill drift". No automated check was proposed for any of them,
because each is a one-off authoring defect rather than a recurring pipeline error,
which the classification step is meant to distinguish.

### Limits

This retro ran on an authoring session, not an analysis run, so the pipeline
categories (worker economy, checkpoint reuse, methodological leakage) are
unexercised. The severity ordering and the preference for checks over rules are
untested against a real analysis failure.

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

The read list now names the decision record, so a retro sees what was decided,
not only what ran.

## Storage-waste prevention revision — 2026-12-18

Documentation-only change: added the storage save/checkpoint gate pointing to
**storage-reconciliation**, so full object copies are not retained per stage,
model or candidate policy. Official structural checker passed; existing
functional tests were not rerun for this prose-only revision. This does not
establish independent-agent behavior or change scientific decisions.
