# Development validation

## 2026-11-23

### Scope

Prose workflow with no scripts. No research object was loaded, so this is a
file-only authoring task, exempt from the persistent-analysis gate. No Slurm
allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/grill-analysis
PASS grill-analysis: 1097 words, 8 sections, 7 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

The first run failed on the then-missing `references/validation.md` link only.

### Activation cold read

Prompts that should trigger:

1. "Before we rerun the integration, walk me through the decisions."
2. "We need to pick a DE model and comparators for the May vs Sep contrast."
3. "Is this reanalysis design sound enough to run?"

Near-misses that should not:

1. "Run the QC and clustering on the new capture."
2. "Write up the results of the completed reanalysis."
3. "Add a skill for spatial deconvolution."

Reading the description cold, (1)–(3) fall under the planning, model-choice and
design-review branches. The near-misses name execution, reporting and skill
authoring, which the exclusion clause assigns elsewhere. This is a judgement,
not a host measurement: activation against the live router was not tested.

### Real-data dry run

Read-only audit against `SCRNAseq/analysis/SCENTINELmay26-reanalysis` (its
`analysis.md`, its Git repository, and the per-question run records).

- `README.md`, `analysis.md` and the run records resolved.
- The project keeps `logs/` per sub-question (`integration/logs`,
  `reference_mapping/logs`, …), not at the project root, and has no `objects/`
  directory. Both pointers were rewritten before release: "the `logs/` of the
  question directory" and "the accepted object's checkpoint path, wherever the
  project keeps it".
- Methods records roughly ten parameter decisions and states an alternative for
  four of them. The record therefore documents what was done more completely
  than why the alternatives lost, which is the gap the Decisions table targets.

### Limits

The dry run establishes that the fact-lookup pointers resolve and that the
record's gap is real. It did not run a live grilling round, so round size,
question ordering and whether the recommendations are useful to Ethan remain
unvalidated in use.
