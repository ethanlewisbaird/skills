# Development validation

## 2026-11-23

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/wayfinder
PASS wayfinder: 1146 words, 10 sections, 9 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "this integration has too many open decisions for
one session"; "map out the whole reanalysis before we start"; "what is the next
decision on the atlas effort". Near-misses: "write the plan for this one
question" (`to-analysis-plan`); "run the next stage" (`implement-plan`); "write
the report". The near-misses name a single settled question, execution and
reporting, which the description excludes.

### Real-data dry run

Audited `SCRNAseq/analysis/2024gal_2026_int`, which holds 20 top-level
sub-question directories (augur, diffusion_pseudotime, iclip_reclustering and
variants, imp_syp_targets, …). That is the shape the skill targets: several
questions sharing a destination, too many to hold in one session.

- A destination can be stated from the project README, and the fog written from
  the directory list without opening any result.
- Twenty sibling directories also show the risk the skill is meant to reduce: the
  frontier is invisible without a map, and "which of these is settled" cannot be
  answered from the layout.
- The cross-project map root (`SCRNAseq/analysis/wayfinder/`) does not exist yet.
  It is created on first use; the skill states that rather than assuming it.

### Limits

The dry run confirms the effort shape and that the map's sections can be
populated from what a project already records. No live map has been charted, so
ticket sizing, the one-decision-per-session rule and the fog/ticket boundary are
unvalidated in use.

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

The parenthetical that allowed a resolved decision into `analysis.md` is gone.
A project effort appends to `logs/decisions.md`; a cross-project effort appends
to `decisions.md` beside its map, in the same format.

## 2026-11-23 — revision: one numbering scheme

Charting the TCGA effort exposed a wrinkle: the map's index listed twelve
migrated decisions (D1–D12) beside eight tickets (T1–T8), which reads as two
numbering systems. The rule now says a ticket resolves into the next `D` entry and
the index names it by ticket title, while decisions migrated before the map keep
their numbers in the same list. The asset's comment carries the same instruction.

Re-run after the change: `check_skill.py` passes with no errors. Still
unvalidated: no ticket has yet been resolved into a `D` entry, so the transition
from `T` to `D` is untested in use.
