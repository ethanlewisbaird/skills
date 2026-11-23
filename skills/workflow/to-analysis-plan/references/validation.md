# Development validation

## 2026-11-23

### Scope

Prose workflow with no scripts. No research object was loaded, so this is a
file-only authoring task, exempt from the persistent-analysis gate. No Slurm
allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/to-analysis-plan
PASS to-analysis-plan: 814 words, 7 sections, 6 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

The template started inside the SKILL.md body. The checker counted its headings
as body sections (16), so the template was moved to `assets/plan_template.md`
and the body now points at it. The first run also failed on the then-missing
`references/validation.md` link.

### Activation cold read

Prompts that should trigger:

1. "Write this up as a plan before we run it."
2. "Record the design we just agreed for the May reanalysis."
3. "Restate the question and comparators for this reanalysis."

Near-misses that should not:

1. "Decide the DE model for me."
2. "Run the plan on the persistent worker."
3. "Draft the Results section."

Reading the description cold, (1)–(3) fall under the settled-design and
recording branches. The near-misses name method choice, execution and reporting,
which the exclusion clause assigns to grill-analysis, implement-plan and
scientific-report-writing. Judgement only; activation against the live router
was not tested.

### Real-data dry run

The nine template sections were audited against
`SCRNAseq/analysis/SCENTINELmay26-reanalysis/analysis.md` (a completed report
with Summary, Results, Limitations and Methods):

| Section | Support in the existing record |
| --- | --- |
| Question and claim | present in the title and Summary |
| Data and provenance | present in Methods: object, Cell Ranger version, cells, genes |
| Experimental units and independence | present: NW and NMA contribute one biological pool each, Mi2 two, age unknown |
| Comparators and contrasts | present: flp as the primary control, gal as composition context only |
| Decisions | chosen values present for ~10 parameters; a rejected alternative for 4 |
| Validation design | present: four held-out fits, 20 subsamples per version, operating-point rule |
| Evidence items | absent as pre-stated falsifying outcomes; only post-hoc Results |
| Out of scope | no section |
| Known limitations | present as `## Limitations` |

Two findings shaped the skill. Decisions without rejected alternatives are the
common gap, so the template makes the rejected column mandatory. Evidence items
are absent before execution, so the plan requires a falsifying outcome per
figure. The plan is written to `logs/plan.md` rather than `analysis.md`, because
the report checker requires non-empty Summary, Results, Limitations and Methods
and a pre-execution plan cannot satisfy that contract.

### Limits

The audit shows the template can be populated from a real record and where the
record is thin. It does not show that a plan written this way improves the
analysis, and no full plan has yet been produced and executed through
implement-plan.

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

The plan no longer copies decisions. `assets/plan_template.md` replaced its
Decisions table with a pointer (`Record:` and `Approved through:`), and the
blocked-entry request now reads `logs/decisions.md`.
