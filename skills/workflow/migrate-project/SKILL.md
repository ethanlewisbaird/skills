---
name: migrate-project
description: Adopt the workflow's records in an existing bioinformatics project without reorganising it: classify the question, audit what its records already prove, seed the decision record with sources and reconstruction dates, and confirm Git tracks it. Preserves finished and dormant work, refuses invented provenance, and catches the .gitignore patterns that silently hide records. Use when an established analysis needs decision and run records, or a project predating the workflow is being resumed; new analyses, report writing and method choices are separate workflows.
license: MIT
---

# Adopt the workflow in an existing project

An established project already holds its evidence in READMEs, run records, lab
notebooks and Git history. This skill turns that into the workflow's decision
record without moving the analysis, inventing provenance or rewriting a report.
The product is a seeded `logs/decisions.md`, the few other artifacts the question
needs, and a commit that puts them under version control.

Which projects to migrate and what a reconstructed entry may claim belong to
Ethan. Placement inside the project record, Git patterns and commit order are
operational.

## Classify the project

| State | Test | Action |
| --- | --- | --- |
| Live question | analysis or a decision is still in progress | migrate it |
| Completed and reported | `analysis.md` is settled | leave it; adopt the workflow at the next question |
| Completed, unreported | results exist, no report | write the report when it matters, then leave it |
| Dormant | no active work | leave it; do not migrate or tidy |

Migrate forward, not backward. A finished analysis is not retro-fitted, because a
record written after the fact cannot recover what was decided at the time.

Completion: every project in scope is classified, with the evidence for the class
(last commit, report presence, recent activity).

Storage cleanup, duplicate-object archiving and moving the data root to `/home`
are **storage-reconciliation**, not part of record adoption. Keep this skill's
inventory read-only and leave existing paths unchanged.

## Inventory it read-only

For each live question, record without changing anything:

- whether it is a Git repository, and whether a parent repository covers it;
- `README.md`, `analysis.md`, `logs/`, run records, accepted objects;
- a lab notebook, `labbook/` or notebook files, and their dates;
- `.gitignore` patterns and the size of what they exclude;
- whether another session is running in the directory.

Completion: a per-project table of what exists and what is missing.

## Propose before moving existing work

Work that predates these standards is meaningful. Anything that moves or is
rewritten is proposed to Ethan first, naming what depends on it and how the
evidence survives. Adding records is additive and is reported, not negotiated. A
restructure — splitting a 1,900-line README, for instance — is always a separate
proposal.

Completion: the plan names every file created and every file moved, and the moves
are agreed before they happen.

## Seed the decision record

Write `logs/decisions.md` in the question directory. The entry format is owned by
**grill-analysis**: one entry per decision, with date, status, class, chosen value,
rejected options and what it blocks.

Read these sources, in this order, and take a decision only from the one that
proves it:

| Source | Proves |
| --- | --- |
| run records in `logs/` | parameters, comparisons and their stated reasons |
| `analysis.md` Methods | what was done and with which values |
| `README.md` status or decision sections | scope, accepted outputs, corrections Ethan made |
| `git log` | order, and which change introduced a value |
| lab notebook or notebook files | the earliest date and the historical intent |

Rules that keep the record honest:

- mark every entry `(reconstructed)` with its source path and the date of writing;
- where the source states no rejected option, write "not recorded" and move on;
- never invent a seed, session name or Slurm job — "not recorded" is the value;
- an item the record calls provisional is `blocked`, not `chosen`;
- append only; a changed decision is a new entry that supersedes the old one.

Completion: every entry cites a source, no value is invented, and every
provisional item is marked `blocked`.

## Choose the other artifacts

| Artifact | Create when | Note |
| --- | --- | --- |
| `logs/plan.md` | the question is not yet run and no status section exists | otherwise the README status serves, and the record says so |
| `logs/legacy_runs.md` | past runs exist without run records | cite scripts, headers, labbook dates and sessionInfo; state what is unrecoverable |
| `wayfinder.md` | more than one session of decisions remains | destination and frontier; see **wayfinder** |
| `logs/questionnaire_<slug>.md` | a metadata gap blocks a decision | see **to-questionnaire** |
| `analysis.md` | never here | it is the report, and an existing one is left untouched |

Do not create a second copy of a scope statement. When a README already carries
the status and the accepted outputs, the plan lives there and the decision record
points at it.

Completion: every artifact is either created or explicitly ruled out with a
reason.

## Make Git track the records

A record outside Git is not a record. Check before writing:

```
git check-ignore -v logs/decisions.md
```

A project whose `.gitignore` excludes `logs/` wholesale hides the decision
record. Ignore the contents, not the directory, and keep nested run logs out:

```
/logs/*
!/logs/*.md
*/logs/
*/*/logs/
```

Re-check three cases: `logs/decisions.md` is trackable, a root `logs/*.json` is
ignored, and a nested `glioma_programs/logs/` file is ignored.

A record that cites `tables/` or `figs/` the repository excludes states the
exclusion and cites the commit that produced them.

Completion: the three `check-ignore` results are recorded.

## Validate

- every reconstructed entry's source path exists;
- no seed, session or job was invented;
- `check_report.py` still passes on any `analysis.md` in reach;
- `git status` shows only the intended additions;
- each artifact the record names exists at the named path.

Run the checks and state the result, rather than asserting the record is good.

Completion: the five checks are run and their outcomes stated.

## Commit per question

One commit per migrated question, staging the files the plan named and nothing
else: `Adopt workflow records for <question>`. When another session is working in
the directory, stage explicitly rather than with `git add -A`, so its uncommitted
work is not swept into the commit.

Completion: the commit exists and its file list matches the plan.

## Hazards

| Hazard | Check |
| --- | --- |
| `logs/` ignored wholesale | `git check-ignore`, then the anchored patterns above |
| a record cites a table or figure Git excludes | say so in the record and cite the producing commit |
| several questions in one directory | migrate the question, not the parent |
| one accepted object shared by several questions | record it once in the owning question and reference it |
| the only provenance is a notebook | cite it and its date; do not transcribe it as contemporaneous |
| partial decision notes in an old README | move them into the record as reconstructed entries, leaving a pointer |
| no Git repository | initialise one at the analysis root, with `.gitignore`, before staging |
| a session is running in the project | add files only; do not move or rewrite what it is editing |
| a sub-project already keeps a decision table in its README | leave it until the work is accepted, and point at it |
| the project forbids a root `logs/` directory | put the record at the project root as `decisions.md` and state why in its header |

Completion: each hazard encountered is avoided or recorded in the commit message
or validation record.

## What this skill does not do

It does not choose a method, supply a reconstructed rationale, write the report,
chart a multi-session effort (**wayfinder**) or draft a questionnaire
(**to-questionnaire**). It does not reorganise existing work beyond the agreed
plan. Development checks are in [the validation record](references/validation.md);
the three completed migrations are in [the worked examples](references/worked_examples.md).
