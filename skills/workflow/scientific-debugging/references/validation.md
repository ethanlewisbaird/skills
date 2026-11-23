# Development validation

## 2026-11-23

### Scope

Prose workflow. No research object was loaded: a file-only authoring task,
exempt from the persistent-analysis gate. No Slurm allocation was used.

### Structural check

```
python3 skills/bioinformatics-skill-authoring/scripts/check_skill.py skills/workflow/scientific-debugging
PASS scientific-debugging: 787 words, 7 sections, 6 completion criteria, 1 reference pointers, 0 errors, 0 warnings
```

### Activation cold read

Prompts that should trigger: "the counts doubled after subsetting"; "DE comes out
inverted for the control"; "the marker vanished after normalisation"; "this
integration silently dropped samples". Near-misses: "cluster the data" (design);
"choose the DE model"; "the UMAP looks odd" without a stated expectation. The
near-misses name design, method choice and an unanchored visual impression, which
the description excludes.

### Real-data evidence

The failure class is documented in this repository rather than invented. The
`cluster-lineage-tracing` validation record describes a topology run that divided
cluster-pair totals by `k` rather than by cells times `k`, inflating every edge by
the source cluster size. Nothing threw; the effect looked like biological
reversal until a size-normalisation invariant disagreed with the expected
symmetry.

That case exercises the two claims the skill rests on: a silent numerical defect
can pass a successful run, and an invariant (edge symmetry under a known
construction) is what makes it red. It also confirms that the "no correct seam"
branch is real, since the wrong quantity was computed inside a pipeline stage.

### Limits

No new debugging run was performed, and Phases 1, 5 and 6 were not exercised end
to end. The ranking of hypotheses and the minimisation loop remain unvalidated
against a live defect.
