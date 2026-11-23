# Development validation

## 2026-11-23

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/pilot-probe
PASS pilot-probe: 644 words, 8 sections, 7 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "try it on two samples and see if the structure
survives"; "make a quick version of this figure so we can argue about it";
"before committing, does this covariate regression eat the signal". Near-misses:
"run the approved plan"; "decide the resolution"; "write the figure for the
paper". The near-misses name execution, decision and reporting, which the
description excludes.

### Real-data check

`SCRNAseq/analysis/SCENTINELmay26-reanalysis/subset_reanalysis/` is the existing
pattern the skill points at: `code/`, `figs/`, `objects/`, `tables/` and a
`README.md`, kept beside the main analysis rather than inside it.

The audit also exposed a difference. That directory is a *retained* analysis, not
a probe: its artefacts stayed, and nothing marks it as disposable. The skill's
deletion rule is therefore not demonstrated by prior work, and the naming rule
(`probe_<question>_<date>`) is new.

### Limits

No probe was built. The claim that subsetting answers a method question cheaply is
unvalidated here, and the retention rule has no precedent in this repository, so
it depends on the decision row being written first.
