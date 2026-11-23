# Development validation

## 2026-11-23

### Scope

Prose workflow that reads project files and writes two or three records. It loads
no research object, so this is a file-only authoring task, exempt from the
persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/migrate-project
PASS migrate-project: 1236 words, 10 sections, 9 completion criteria, 2 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger:

1. "This project predates the workflow, get its records in order."
2. "We are resuming an old analysis; where are its decisions?"
3. "Adopt the decision record in the May reanalysis."

Near-misses that should not:

1. "Start a new analysis of the May capture."
2. "Rework this project's directory layout."
3. "Write the report for the completed analysis."

Reading the description cold, the triggers name an existing project needing
records. The near-misses name a new analysis, a restructure (which the skill
proposes rather than performs) and reporting. Not host-measured.

### Evidence

The workflow was written from three completed migrations, each with its commit:
`Dec25 segmentation evaluation` (`d230ab2`), `nanoCT normalisation and inference`
(`99f73d1`) and `TCGA fly tumour vs human glioma` (`9cdb76d`, `ba9fb0c`,
`038b8b7`). Details are in [the worked examples](worked_examples.md).

Two rules come from failures rather than imagination:

- the wholesale `logs/` exclusion that made the first record invisible to Git;
- the `logs/*` replacement that un-ignored six nested log directories, and the
  anchored patterns that fixed it.

The reconstruction rule was exercised on contemporaneous records in all three
projects. One blocked item (the calibration nulls) was correctly carried as
`blocked` rather than accepted.

### Limits

Only live questions were migrated. The completed-and-reported, completed-
unreported and dormant branches are reasoned, not exercised, and a project whose
records exist only in a notebook was not tested. No project without Git was
migrated. The skill's classification therefore has one validated branch out of
four, and nothing here establishes that a migrated record improves a later
session.
