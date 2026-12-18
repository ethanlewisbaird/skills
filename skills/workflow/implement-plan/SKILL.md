---
name: implement-plan
description: Execute a frozen analysis plan on a persistent interpreter: confirm the worker and accepted object, run stages in dependency order reusing checkpoints, run the plan's validation design, and update the run record and narrative. A deviation from the plan stops and returns to the decision request, and validation is written to catch a named error rather than to show success. Use when logs/plan.md is approved, or when resuming approved work from a checkpoint; choosing methods, settling open decisions and writing the report are separate workflows.
license: MIT
---

# Execute the analysis plan

The input is a plan at `logs/plan.md` whose methodological rows are all
`chosen`. This skill runs it, records the run, and leaves the accepted object
plus the evidence the report needs. It does not choose a method, and a deviation
is a stop rather than an improvisation.

## Confirm the plan and the object

Check three things against the project, not against memory:

- the plan status is `approved` and no entry in `logs/decisions.md` is `blocked`;
- the object path, version and date match the plan's provenance;
- the code commit matches the plan's baseline.

A blocked entry, a newer object or a changed input reopens the decision. Stop and
return to **grill-analysis**; a stale plan is not a licence to proceed.

Completion: the three checks are stated, or the stage is stopped with its reason.

## Confirm the worker

Use **persistent-analysis** before any object is loaded:

- find an existing session that holds this object and verify it is alive;
- launch or recover a session when none fits;
- record the session name and Slurm job at the start, not at the end.

One object has one writer. A second interpreter must not be pointed at an
accepted object, and an object-loading stage does not fall back to a one-shot
`Rscript` without explicit approval.

Completion: a live session is named, and its Slurm job is in the run record.

## Run the stages in order

Follow the plan's dependency order and reuse the checkpoints it names. A stage
that modifies the object writes a new full checkpoint only when the plan names an
explicit accepted or downstream-needed checkpoint; an accepted object is never
overwritten in place. Otherwise persist derived tables and coordinates and discard
the in-memory model. Before saving another full copy, archive the superseded
checkpoint through **storage-reconciliation**.

Persist plot-ready derived data (embeddings, assignments, cluster and sample
metadata) before discarding a model. Re-running a fit to recolour a figure is a
defect, not a cost of the work.

Completion: each stage has its checkpoint or table path, no accepted object was
overwritten, and no unneeded full object is retained.

## Validate before the stage that could break it

Write the check that goes red for the error the stage could introduce, then run
the stage. A check that cannot fail is not a check.

| Error the stage could introduce | Check that goes red |
| --- | --- |
| duplicated, shuffled or dropped cell IDs | ID-set and count equality against the input |
| counts altered by filtering or subsetting | library-size and gene-total invariants |
| metadata joined to the wrong cells | sample-by-genotype cross-tabulation |
| inverted sign in a contrast | known-positive control with a stated direction |
| marker detection lost after normalisation | positive-control gene at its expected level |
| composition shift read as biology | shift against the plan's stated null |

The plan names the checks; this skill runs them where they can fail, not once at
the end.

Completion: every named check has a recorded pass or fail, including checks that
could not run and why.

## Record the run

One run record per substantive run in the question's `logs/`. Where the project
already has `*_run.json` records, extend that schema rather than inventing a
second one; the fields below are the minimum either way.

| Field | Required content |
| --- | --- |
| question | the question the run serves, in one line |
| approval | who approved the plan and when |
| command | the exact invocation |
| commit | the code commit, and any uncommitted change used |
| inputs | object path, version, cell and sample counts |
| parameters | every value that changes the result, including the seed |
| environment | package versions or the environment record |
| execution | backend, persistent session and Slurm job, or the explicit exemption |
| status | completed, failed or partial, with the reason |

For a new JSON record, copy the [run-record template](assets/run_record_template.json)
and run the [record checker](scripts/check_run_record.py). Extend an existing
project schema instead of migrating it. Slurm-backed object work needs a
non-empty session and job. A file-only stage states why no research object was
loaded. An unscheduled host records its persistent or detached session, backend,
reason and decision or approval reference; a missing Slurm job is valid only in
that exempt branch.

Completion: every field is filled or its exemption stated, and the checker passes.

## Update the narrative and commit

Summarise the chosen entries from `logs/decisions.md` in `analysis.md` Methods —
the parameters, comparators and models that stood at the report's date — add the
results the stages produced, and update Limitations where a stage revealed one.
Link the figures; producing the report is **scientific-report-writing**.

Commit code, plan and run record. Objects, large data and rendered output stay
out of Git. The message states the stage and the lesson.

Completion: the narrative reflects the run, and the commit is made.

## Hand over

Figures and claims go to **scientific-report-writing**. An inferential claim goes
to `statistical_reviewer` before it is written as a conclusion. A deviation, a
blocked entry or a contradicted decision goes back to **grill-analysis**.

Completion: the next skill is named, or the stage is closed with its result.

## What this skill does not do

It does not choose or revise a method, turn a result into a biological
conclusion, or write the report.

## Validation

Run `python3 tests/test_check_run_record.py`. The fixtures, red cases and limits
are in [the validation record](references/validation.md).
