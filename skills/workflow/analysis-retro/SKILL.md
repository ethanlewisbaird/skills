---
name: analysis-retro
description: Improve the agent's environment after a bioinformatics session by reading the transcript, run records, logs and Git history, then proposing concrete edits to skills, AGENTS.md and automated checks. Prefers an invariant that catches the error over a rule that describes it, and looks for methodological leakage, stale or missing workers, checkpoints reused after an input change and incomplete run records. Use when a session cost more than it should, an error escaped, or Ethan asks for a retrospective; analysing new data, validating a claim and writing the report are separate workflows.
license: MIT
---

# Retro on a session

A retro changes the environment, not the narrative. The product is a short,
severity-ordered set of candidates with the evidence for each, followed by the
accepted edits committed. A prose report about the session is not the product.

## Read the primary sources

Read the session itself, not a summary of it:

- the transcript, if it is available on this machine;
- the run records and the decision record in the question's `logs/`;
- `git log` and the diff for the session's commits;
- `analysis.md`, and the plan at `logs/plan.md` if one exists;
- the skills and `AGENTS.md` lines the session actually used.

Default to the current session when none is named.

Completion: each source is either read or explicitly unavailable.

## Look in these categories

Adapted from the upstream retro, in the order that usually pays:

| Category | Look for | Use when |
| --- | --- | --- |
| Automated checks | an invariant that would have caught the error: duplicate IDs, count sums, sign direction, positive-control absence, composition against a null | the agent made a mistake a check could catch |
| Methodological leakage | a cutoff, model, comparator, covariate or partition settled by the agent rather than Ethan | any decision was made without an approved row |
| Worker and state | stale session, second writer, object reloaded for a recolour, fitting rerun for a plot, expensive exploration | a stage cost more than it should |
| Record completeness | missing session name, Slurm job, commit, seed or input version | a run cannot be reproduced from its record |
| Navigation | the accepted object, checkpoint, script or run record took searching | the session spent time finding something it had used before |
| Storage waste | multiple full object checkpoints, duplicated inputs, unarchived raw runs or per-method outputs left local | project size grows or a save duplicates an accepted object or shared input |
| Skill drift | a skill teaches a superseded setting, an earlier dataset's value or a command that no longer exists | a skill was loaded and misled |
| AGENTS.md | duplicated rules, no-ops, standing instructions that belong in a check | the steering file grew or contradicted itself |
| Tool economy | repeated object loads, full-table reads, token-expensive calls | an expensive call repeated |

A repo with no guardrail at all is itself the finding: an unrun check is not a
neutral default.

Completion: every category is either examined or dismissed in one line.

## Prefer a check over a rule

Classify each failure before proposing a fix:

| Failure | Fix |
| --- | --- |
| mechanical: a fixed pattern, a banned call, a required column, an ordering rule | a deterministic check in the pipeline or a pre-commit hook |
| judgement: cross-file consistency, "matches the surrounding method", a claim's strength | a rule in the skill or `AGENTS.md` |

Default to building the check. A rule that describes an error the pipeline could
detect is the more expensive half of the fix. Reserve prose for what no check can
substitute for.

A check earns its place only if it can fail on the case that occurred; replay that
case against it before proposing it.

Completion: each candidate is classified, and every proposed check has been shown
to fail on the observed case.

## Propose in severity order

Present candidates to Ethan before editing:

- what happened, with the file or record that shows it;
- the smallest edit that prevents a repeat;
- whether a check replaces the rule;
- what the edit costs, and what it might break.

Rank by severity, not by ease. Do not batch three speculative improvements into
one proposal; a hunch without an observed failure is not a candidate.

Completion: the list is presented with evidence and severity, and Ethan has
chosen what to apply.

## Apply and commit

Apply the accepted edits. A skill revision goes through
**bioinformatics-skill-authoring**, including its tests and validation record. A
statistical concern goes to `statistical_reviewer`; the retro does not settle it.
Commit the environment change with a message naming the lesson.

Completion: the accepted edits are committed, and any skill revision has its
validation record updated.

## What this skill does not do

It does not analyse new data, validate a claim, rewrite an accepted result or
write the report. It does not treat its own candidates as approved. Development
checks are in [the validation record](references/validation.md).
