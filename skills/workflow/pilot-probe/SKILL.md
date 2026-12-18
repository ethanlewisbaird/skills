---
name: pilot-probe
description: Answer one design question with a throwaway probe: a subset run, a synthetic fixture or a rough plot that raises the fidelity of a discussion before the real analysis is committed. Runs on a persistent worker without touching the accepted object, keeps the decision and deletes the artefact, and records what the probe settled. Use when a method, a parameter or a figure design cannot be settled on paper, or when a reviewer needs something concrete to react to; a settled question and its real run are separate workflows.
license: MIT
---

# Pilot probe

A probe is throwaway work that answers a question. The question decides its shape.
The output is a decision; the artefact is disposable. Confusing the probe with the
analysis is the failure this skill prevents.

## Name the question

Write the question in one line before building anything:

- "Does this covariate regression remove the structure or the biology?"
- "Does the cluster boundary at 0.6 match what the markers show?"
- "Is this figure readable at two panels per genotype?"

A probe without a stated question becomes an unowned analysis. If the question is
already settled, stop: it belongs in **to-analysis-plan**.

Completion: the question is one sentence, and it is open.

## Pick the cheapest probe

| Question | Probe |
| --- | --- |
| does this model or parameter behave as expected | subset run: two samples or a few hundred cells, through the real stage |
| is the claim plausible at all | synthetic fixture with a planted effect and a null |
| what will the figure look like | rough plot on the real coordinates, no styling |
| will this rule produce the groupings wanted | a table of assignments, not a figure |

Take the smallest thing that can settle it. A four-hour subset run for a question a
90-second synthetic fixture can answer is the wrong probe.

Completion: the probe form is chosen and its size is stated.

## Keep it off the accepted object

Run on the persistent worker, and load the accepted object read-only. Prefer a
memory-only probe or a small table; if a full probe checkpoint is unavoidable,
write it to a checkpoint named `probe_<question>_<date>`, never over an accepted
checkpoint and never into a shared object. Follow **storage-reconciliation** before
creating or removing a full probe object.

No persistence, no side effects on the project's metadata, no edits to the pipeline
that the real run depends on.

Completion: the accepted object and its checkpoints are unchanged; the diff of the
project code outside the probe script is empty.

## Skip the polish

No tests, no error handling beyond runnable, no abstraction, no package structure.
Hard-code the subset, the parameters and the path. Print the full relevant state
after each step, so the discussion is about the result rather than about what the
probe did.

A probe that takes a day to make runnable has stopped being a probe.

Completion: the probe runs from one command, and it prints the state it produced.

## Record what it settled

Write the verdict into the decision entry it informs in `logs/decisions.md`:

| Field | Content |
| --- | --- |
| Question | the one line from step 1 |
| Verdict | settled, or not settled and why |
| Observation | the number, the figure or the table that settled it |
| Limit | what the probe could not show at its size |

A probe that settles nothing is also a result: record it so the question is not
re-probed.

Completion: the decision entry carries the verdict, the observation and the limit.

## Delete the artefact

Delete the probe's objects and figures once the decision is recorded. Keep the
script only when it encodes the decision more precisely than prose (a rule, a
parameter set, a filter), and then name it `probe_` and point at it from the
decision entry. Never list a probe artefact as an accepted output.

Completion: the artefacts are gone or named as probes, and nothing in the project's
accepted outputs references them.

## Hand over

The decision goes back to **grill-analysis** if it is methodological, to
**to-analysis-plan** if the plan is open, and to **implement-plan** when the way is
clear.

Completion: the next skill is named.

## What this skill does not do

It does not settle a method on Ethan's behalf, produce a result that enters the
report, or replace the real run. Development checks are in
[the validation record](references/validation.md).
