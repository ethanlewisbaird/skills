# Validation record

## 2026-12-04 — synthetic test and real-data run

Environment: Python 3.10.16 with `loompy`, `pandas`, `numpy`, `scipy`,
`pyarrow` (`/home/ebaird/miniconda3/envs/pyscenic`); R 4.4.2 with Seurat 5.3.0
(`/home/ebaird/miniconda3/envs/R_process7`).

### Synthetic test

```
python3 tests/test_consensus.py
```

The fixture builds five ctx-style tables with known (TF, sign, target) units and
checks: activating and repressing units stay separate; repeated motif rows merge
into one target set; a unit present in three runs is kept at `--min-runs 3`; a
target present in only one of three runs is dropped; a unit below the
minimum-target rule is dropped; duplicate targets do not inflate the count.
Pass: 8 assertions.

### Structural check

Run the checker from the installed **bioinformatics-skill-authoring** skill
against this folder. It checks frontmatter, name/directory agreement, dead
pointers, orphan references and placeholders. Pass: no errors.

### Activation prompts

Should trigger:

1. "Run SCENIC on the accepted object and give me TF regulons per cluster."
2. "Compare regulon activity between the knockdown and control."
3. "Is this pySCENIC consensus stable enough to interpret?"

Should not trigger (neighbouring skills):

1. "Test differential expression between conditions within a cluster."
2. "Integrate the samples and compare Harmony with RPCA."
3. "Annotate the clusters with marker genes."

### Real-data evidence

The SCENTINEL September 2025 / March 2026 run:

- Persistent session `scentinel-scenic-r`, job `47670`, 8 CPUs / 64 GB, R 4.4.2.
- Accepted object `gal_reference_rpca.rds`: 57,851 cells × 10,147 genes; 695
  TFs present; 8,400 genes and 682 TFs in the dm6 v10nr database.
- GRNBoost2 array `47683`, seeds 42–46, 24 workers, 64 GB; 19 h 55 min to
  22 h 18 min per run; 5.8–6.8 GB peak RSS.
- cisTarget array `47688`, 16 workers, 48 GB; 7–8 min per seed.
- Consensus `47694`: 185 TF/sign units, 92 in at least three runs, 60 consensus
  regulons, 38 in 5/5, 16 in 4/5, 6 in 3/5; median 69.5 targets; median
  Jaccard 0.364. All 60 were activating.
- AUCell `47695`: 57,851 × 60 matrix.
- Stringent set (5/5, ≥20 targets): 32 regulons. Five-run permuted pilot null at
  the same rule: 5.
- Negative controls: real pilot 308 modules/102 units versus permuted 370/112;
  full shuffled adjacency 172/74 versus real 272/101; real seeds 42/43 69/128
  units with median Jaccard 0.40.
- QC: atlas-minus-query activity centred on zero (median absolute 0.006, none
  above 0.1); TF-expression correlation median 0.17; 13 of 60 regulons
  correlated with library size at |rho| > 0.2.

The project report is `pyscenic/analysis.md`; hashes, commands and job IDs are
in `pyscenic/logs/run_record.md`; the 2024 audit is in
`pyscenic/logs/old_pipeline_audit.md`.

### What this validation does not establish

- The false-positive floor was estimated on 2,200 cells, not on 57,851; the
  full-size floor may differ.
- The regulons are co-expression modules filtered by motif enrichment; the run
  does not establish causal regulation or direct binding.
- The genotype comparison is descriptive. The design has one sample per
  knockdown except pros, and genotype is partly confounded with batch.
- The Imp/Syp correlations and overlaps are broad and do not show that Imp or
  Syp regulates the inferred TFs.
- Software behaviour and stability are not a biological conclusion.

## Storage-waste prevention revision — 2026-12-18

Documentation-only change: added the storage save/checkpoint gate pointing to
**storage-reconciliation**, so full object copies are not retained per stage,
model or candidate policy. Official structural checker passed; existing
functional tests were not rerun for this prose-only revision. This does not
establish independent-agent behavior or change scientific decisions.
