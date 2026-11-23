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
