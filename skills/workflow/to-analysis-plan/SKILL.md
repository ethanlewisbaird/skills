---
name: to-analysis-plan
description: Turn a settled design discussion into a frozen analysis plan in the project's logs/plan.md, without interviewing. Every unsettled methodological choice stays blocked with its options and a recommendation rather than taking a default, and every promised figure becomes an evidence item naming what result would falsify the claim. Use when a design is settled enough to write down, when recording a plan before execution, or when a reanalysis needs its question and comparators restated; running the analysis, grilling open questions and writing the report are separate workflows.
license: MIT
---

# Write the analysis plan

A plan is a claim, the design that tests it, and the evidence that would
overturn it. This skill synthesises the current conversation into that plan and
freezes it at approval, so a later reader can see what was intended before the
results were known. It does not interview and it does not choose a method.

## Read the project state

Read before writing: the conversation, `README.md`, any existing `analysis.md`,
`logs/decisions.md`, the rest of `logs/`, and the pipeline code the plan will run.
Use the canonical terms the project already records; a plan that renames the
object, the unit or the comparator is already ambiguous.

When the design is not settled, stop. An unsettled design belongs to
**grill-analysis**, not to a plan with holes in it.

Completion: the accepted object, its version and the unit of replication are
named from the record, not from memory.

## Replace user stories with evidence items

Upstream's spec asks for user stories. An analysis has no users; it has claims
and the figures that carry them. For every promised figure or table, state:

- what it must show to support the claim;
- what result would falsify the claim;
- which decision entry it depends on.

A figure with no falsifying outcome is decoration and does not belong in the
plan. This is the one place a plan can catch a weak design before the compute is
spent.

Completion: every promised figure has a falsifying outcome, and no figure lacks
a decision to depend on.

## The plan template

Write the plan to `logs/plan.md` in the question directory, never into
`analysis.md`: `analysis.md` is the report and must stay conformant to the report
contract until results exist. The plan holds the design and the evidence it must
produce. Decisions are not copied into it; it points at `logs/decisions.md`, and
its approval date fixes which entries count. The structure of the whole project
record is in **grill-analysis**.

Copy [`assets/plan_template.md`](assets/plan_template.md) and fill it, in this
order:

| Section | Holds |
| --- | --- |
| Question and claim | the question, and the claim at the strength the design could support |
| Data and provenance | object path, version and date, cells and samples, upstream run record |
| Experimental units and independence | the unit of replication, pairing and confounding |
| Comparators and contrasts | what is compared with what, and the membership rule |
| Decision record | the path to `logs/decisions.md` and the last entry approved for this plan |
| Validation design | the checks that would catch a specific error, and the nulls |
| Evidence items | figure, claim, falsifying outcome, decision it depends on |
| Out of scope | work ruled beyond this question |
| Known limitations | what the design cannot separate, stated before the result |

Empty sections are honest; a filled section whose content was assumed is not.

Completion: the file exists at `logs/plan.md` and every heading is either filled
or explicitly marked `none`.

## Never fill a method default

Every methodological entry in `logs/decisions.md` carries one of two statuses:

| Status | Meaning | Effect |
| --- | --- | --- |
| `chosen` | Ethan answered, and the conversation records the answer | the entry blocks nothing further |
| `blocked` | not answered by Ethan, however strongly implied | every stage it blocks pauses |

A default, a package setting, an earlier dataset's choice, "as before" and the
agent's own preference are all `blocked`. A choice Ethan mentioned while thinking
aloud is `blocked` until confirmed. When a blocked entry would halt the whole
plan, say so; do not invent a provisional value to keep going.

Completion: every methodological entry is `chosen` with its evidence or
`blocked` with options and a recommendation.

## Present the blocked list once

Collect every `blocked` entry from `logs/decisions.md` into one numbered request:
the choice, two to four options with their assumptions and downstream effects, a
recommendation and why, and the stages that wait. State which work is independent
and can proceed.

This is not a second interview. The questions already exist as entries; asking
again is duplication, and a question invented here belongs back in
**grill-analysis**.

Completion: one request is presented, and the paused stages are named.

## Freeze, then hand over

On approval: record the date, the approver, the code commit and the last approved
decision entry at the top of the file, then stop editing the plan. Later changes
are a new version with `superseded by`, never a silent rewrite. A decision that
changes after approval is a new entry in `logs/decisions.md`; it does not edit the
entry the plan approved.

Hand over to **implement-plan**. If the plan is approved but the question is too
large for one session, the effort is mapped with **wayfinder** instead.

Completion: `logs/plan.md` is frozen, and the next skill is named.

## What this skill does not do

It does not settle a design question, run a stage, choose a method or write
results. Report structure belongs to **scientific-report-writing**; the plan is
not a report. Development checks are in
[the validation record](references/validation.md).
