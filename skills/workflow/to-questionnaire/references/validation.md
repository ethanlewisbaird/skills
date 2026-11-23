# Development validation

## 2026-11-23

### Provenance

Light fork of upstream `to-questionnaire`. Kept: interview only the send, the
discovery-questionnaire structure, answer stubs, most-important-first. Added: the
data-first check, the `logs/` location, the link from the blocked decision entry and
the rule that the recipient supplies facts rather than method choices.

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/to-questionnaire
PASS to-questionnaire: 517 words, 6 sections, 5 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "we do not know whether those two libraries are
technical or biological replicates"; "ask the facility what chemistry was used";
"the age of the NW sample is missing, who would know". Near-misses: "write the
Methods section"; "decide the comparator"; "find the metadata in the object". The
near-misses name reporting, decision and an in-project lookup, which the
description excludes.

### Real-data evidence

`SCENTINELmay26-reanalysis/analysis.md` states that NW and NMA each contribute one
biological pool, Mi2 two, and that "NW age is unknown". Age is exactly the class
this skill targets: it changes how a genotype contrast can be read, it is not
recoverable from the object or the run records, and it is held by whoever
generated the samples.

The same record shows the boundary working: pool composition was recoverable from
the project's own metadata and is documented, while age was not. Asking for pool
composition would have been the failure the data-first step prevents.

### Limits

No questionnaire was sent, so recipient framing, length and answer quality are
untested. The claim that one pass is usually enough is inherited from upstream and
unverified here.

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

The questionnaire is linked from the blocked entry it unblocks, and the answer is
recorded in that entry.
