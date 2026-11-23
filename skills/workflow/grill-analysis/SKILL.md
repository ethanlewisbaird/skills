---
name: grill-analysis
description: Sharpen a bioinformatics analysis design through a relentless interview. Work a design tree in numbered rounds, one question per decision with a recommendation, until the frontier is empty. Separates the methodological choices Ethan owns from the operational ones the agent settles, looks facts up instead of asking for them, and records each decision with the alternatives it beat. Use when planning an analysis, choosing a partition, model, comparator or normalisation, scoping a reanalysis, or stress-testing a claim before it is run; running the analysis, producing figures and writing the report are separate workflows.
license: MIT
---

# Grill an analysis

A design is ready to run when every decision it depends on has been asked,
answered by Ethan and written down with the alternatives it beat. This skill
produces that decision record and an empty frontier. It never runs the analysis,
chooses a method, or accepts a default on Ethan's behalf.

## Work the design tree

Every decision branches into the decisions that hang off it. Work the tree in
rounds. The **frontier** is every decision whose prerequisites are settled: the
questions answerable now without guessing at answers not yet heard. Ask the
whole frontier in one round, then wait.

```
❓ Q1 — <question title>: <body, with the options where options exist>

➡️ <recommended answer> — <one-line reason>

---

❓ Q2 — ...
```

Word each question so "yes" accepts the recommendation. Number every question;
a round without numbers cannot be answered reliably.

Each round of answers reshapes the tree: settled decisions push the frontier
outward and unblock questions that depended on them. Recompute the frontier and
ask the next round. A question whose answer depends on another question still
open in this round belongs to a later round.

Completion: a round is asked, every question numbered, every question carrying a
recommendation.

## Split methodological from operational

Tag every question before asking it, because the tag decides who answers.

| Class | Examples | Who decides |
| --- | --- | --- |
| `[method]` | normalisation, QC cut-offs, doublet rate, covariate regression, variable features, PCs, resolution, accepted partition, DE model and comparators, mapping policy, validation design incl. nulls and permutations | Ethan, every time |
| `[ops]` | file layout, function and checkpoint names, scheduler flags, rendering, run-record format | the agent, stated and proceeded |

Never put an `[ops]` question to Ethan: decide it, state it in one line, and
continue. Never dress an operational choice as settled policy, and never let a
methodological choice pass as operational because it looks small.

A recommendation is not approval. A package default, an earlier dataset's
setting, a reviewer's preference and a co-author's habit are all
recommendations. Silence, elapsed time, a prior session and the agent's own
confidence are not answers.

Completion: every question in every round carries a class tag, and no `[ops]`
question was asked.

## Look facts up

Finding facts is the agent's work. Decide nothing, ask nothing, until the
project has been read:

- `README.md` and `analysis.md` for the question, the accepted object and the
  report already written;
- `logs/decisions.md` for the decisions already made and what each blocked;
- the `logs/` of the question directory for the last run record: session name,
  Slurm job, commit, seed;
- the accepted object's checkpoint path and date, wherever the project keeps it;
- the pipeline script for the parameter actually in force;
- `git log` for the last change to that script.

Ask only what no file answers. When a fact is genuinely unavailable and a
question hangs on it, dispatch a fresh-context subagent to find it and ask the
rest of the frontier now rather than blocking the round.

Completion: no question asks for a fact the project already records.

## Sharpen the language

Ambiguity in the nouns is ambiguity in the design. Challenge a term the moment
it conflicts with the project's recorded usage, and propose the canonical form:

| Loose term | The distinction that changes the answer |
| --- | --- |
| cluster, population, state | a partition label, a reference identity, or a transcriptional program |
| sample, donor, capture, library | the experimental unit; independence and pairing depend on it |
| replicate | a biological replicate; technical replicates do not license a condition test |
| absent, undetected, depleted, merged | four different claims, separated by coverage and partition fate |
| marker positive | detected in the object, or enriched against a stated comparator |

When Ethan states how something works, check the code against it and surface the
contradiction. "The script regresses capture, but the design called capture a
biological unit — which is it?" is a better question than a silent choice.

Completion: every overloaded term in the design has one canonical meaning
recorded, or an explicit open question about it.

## Probe with scenarios

Invent the case that breaks the design before the data does. A scenario question
is cheap here and expensive after the run:

- one capture contributing three cells to a cluster;
- a donor appearing in both conditions, or one genotype measured at one age;
- a marker that is also positive in the negative control;
- the same population splitting at a higher resolution;
- a transfer set that spans four labels at 90% coverage.

Ask what the design would conclude in that case. A design that cannot be
stated for the edge case is not settled.

Completion: at least one adversarial scenario per claim has been put to Ethan
and answered, or recorded as a known limit.

## Record each decision as it lands

Write the decision down when it is made, not at the end of the session, in the
question directory's `logs/decisions.md`. That file is the single decision
record; it exists from the first answered question.

One entry per decision:

```
## D7 — Resolution for the accepted partition
Date: 2026-11-23
Status: chosen
Class: method
Chosen: 0.6
Rejected, and why: 0.4 merged two marker-separated groups; 0.8 split one
Blocks: clustering, all downstream contrasts
```

Record the rejected options with the observation that rejected them. That is the
line a later reader needs, and the line that stops the question being reopened.
Record the claim at the strength the evidence supports, not the strength the
design hoped for.

A decision that changes is a new entry that supersedes the old one. An earlier
entry is never edited, so the history of the design survives the change of mind.

Completion: every answered question has an entry, each entry names what it
blocks, and `logs/decisions.md` holds it.

## The project record

One artifact per job, and one location per artifact. Every workflow skill writes
here; none keeps a second copy.

| Artifact | Location | Written by | Lifecycle |
| --- | --- | --- | --- |
| Map, when an effort spans sessions | `wayfinder.md` at the project root, or `wayfinder/<effort>/map.md` at the analysis root | **wayfinder** | an index; links decisions, never holds them |
| Decision record | `logs/decisions.md` | this skill, and any skill that resolves a decision | append-only; superseded entries kept |
| Analysis plan | `logs/plan.md` | **to-analysis-plan** | frozen at the approval date |
| Run record | `logs/*_run.json` and the stage logs | **implement-plan** | one per substantive run |
| Research note | `logs/research_<slug>.md` | **research** | cited, and linked from a decision entry |
| Questionnaire | `logs/questionnaire_<slug>.md` | **to-questionnaire** | deleted once the answer is recorded |
| Probe | a `probe_<question>_<date>` checkpoint | **pilot-probe** | artefacts deleted; the decision kept |
| Report | `analysis.md` | **scientific-report-writing** | its required sections only, and only once results exist |

`analysis.md` is the report. It carries no live decision table and no plan: a
report with empty Results fails its contract, so pre-report records live in
`logs/`, and Methods summarises the decisions that stood at the report's date.

Completion: a record is written to the location in this table, and no artifact
appears twice.

## Stop at an empty frontier

The session ends when the frontier is empty: every branch visited, nothing left
silently assumed. Then state the settled design in a few lines and ask for
confirmation that the shared understanding is real.

Do not start the analysis, write the plan, or move to execution until Ethan
confirms. The next steps hand over: **to-analysis-plan** records the plan,
**implement-plan** runs it.

Completion: the frontier is empty, and Ethan has confirmed the record.

## What this skill does not do

It does not choose a method, run a stage, or write results. It does not replace
`statistical_reviewer` for an inferential claim, and it does not author or revise
a skill: that is **bioinformatics-skill-authoring**. Development checks are in
[the validation record](references/validation.md).
